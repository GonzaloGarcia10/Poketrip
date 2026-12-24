from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from django.shortcuts import render, redirect, get_object_or_404, reverse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.http import JsonResponse, StreamingHttpResponse, Http404
from django.utils.safestring import mark_safe
from django.views.decorators.http import require_POST
import os
import json


def _ld_script(payload):
    """JSON-LD como <script type="application/ld+json">.

    ``json_script`` de Django emite ``type="application/json"``, que Google
    ignora para datos estructurados: las guías y viajes públicos perdían
    Article/FAQPage/BreadcrumbList. Aquí el tipo correcto, con el mismo
    escapado que usa json_script para evitar cerrar la etiqueta antes de
    tiempo con datos de usuario.
    """
    data = (json.dumps(payload, ensure_ascii=False)
            .replace('<', '\\u003C')
            .replace('>', '\\u003E')
            .replace('&', '\\u0026'))
    return mark_safe(f'<script type="application/ld+json">{data}</script>')

from .models import Trip, TripMembership, Document, Expense, ItineraryItem, TripDay, Reservation, AIGeneration
from .forms import TripForm, DocumentForm, ExpenseForm, ReservationForm, InviteForm
from .geocoding import refresh_item_geo
from poketrip.cache import cache_public_html


def _build_trip_summary(trip, *, expenses=None, reservations=None, documents=None, members=None):
    expense_items = list(expenses if expenses is not None else trip.expenses.only('amount'))
    reservation_items = list(reservations if reservations is not None else trip.reservations.only('id'))
    document_items = list(documents if documents is not None else trip.documents.only('id'))
    member_items = list(
        members if members is not None else TripMembership.objects.filter(trip=trip, status='accepted').only('id')
    )
    total_spent = sum((expense.amount for expense in expense_items), Decimal('0'))

    return [
        {'label': 'Días', 'value': (trip.end_date - trip.start_date).days + 1, 'detail': 'duración total'},
        {'label': 'Gastos', 'value': len(expense_items), 'detail': 'gastos registrados'},
        {'label': 'Total gastado', 'value': f'{total_spent:.2f} {trip.currency}', 'detail': 'importe acumulado'},
        {'label': 'Reservas', 'value': len(reservation_items), 'detail': 'reservas guardadas'},
        {'label': 'Documentos', 'value': len(document_items), 'detail': 'archivos subidos'},
        {'label': 'Miembros', 'value': len(member_items), 'detail': 'miembros con acceso'},
    ]


@login_required
def dashboard(request):
    owned = Trip.objects.filter(owner=request.user)
    shared = Trip.objects.filter(
        memberships__user=request.user,
        memberships__status='accepted',
    ).exclude(owner=request.user)
    trips = (owned | shared).distinct().order_by('-start_date')[:6]
    return render(request, 'trips/dashboard.html', {'trips': trips})


@login_required
def trip_list(request):
    owned = Trip.objects.filter(owner=request.user)
    shared = Trip.objects.filter(
        memberships__user=request.user,
        memberships__status='accepted',
    ).exclude(owner=request.user)
    trips = (owned | shared).distinct().order_by('-start_date')
    return render(request, 'trips/trip_list.html', {'trips': trips})


def _sync_trip_days(trip):
    if not trip.start_date or not trip.end_date:
        return trip.days.none()

    trip.days.exclude(date__range=(trip.start_date, trip.end_date)).delete()

    current = trip.start_date
    idx = 1
    while current <= trip.end_date:
        day, created = TripDay.objects.get_or_create(
            trip=trip,
            date=current,
            defaults={'day_index': idx},
        )
        if not created and day.day_index != idx:
            day.day_index = idx
            day.save(update_fields=['day_index'])
        current += timedelta(days=1)
        idx += 1

    return trip.days.prefetch_related('items').order_by('day_index')


def _add_form_error_messages(request, form):
    for errors in form.errors.values():
        for error in errors:
            messages.error(request, error)


@login_required
def trip_create(request):
    form = TripForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        trip = form.save(commit=False)
        trip.owner = request.user
        trip.save()
        _sync_trip_days(trip)
        TripMembership.objects.create(
            trip=trip,
            user=request.user,
            role='owner',
            status='accepted',
        )
        messages.success(request, 'Viaje creado correctamente.')
        return redirect('trip_detail', pk=trip.pk)
    return render(request, 'trips/trip_form.html', {'form': form, 'action': 'Crear viaje'})


@login_required
def trip_detail(request, pk):
    trip = get_object_or_404(Trip, pk=pk)
    # Solo miembros aceptados o el owner pueden ver
    is_owner = trip.owner == request.user
    is_member = TripMembership.objects.filter(
        trip=trip, user=request.user, status='accepted'
    ).exists()
    if not is_owner and not is_member:
        messages.error(request, 'No tienes acceso a este viaje.')
        return redirect('trip_list')

    role = 'owner' if is_owner else TripMembership.objects.get(
        trip=trip, user=request.user, status='accepted'
    ).role
    members = list(TripMembership.objects.filter(trip=trip, status='accepted').select_related('user'))
    trip_summary = _build_trip_summary(trip, members=members)

    # Datos operativos para las tarjetas rápidas del resumen: nada de
    # placeholders, cada tarjeta enseña el estado real de su sección.
    today = date.today()
    days_qs = trip.days.prefetch_related('items').order_by('day_index')
    items_count = 0
    next_item = None
    for day in days_qs:
        day_items = list(day.items.all().order_by('start_time'))
        items_count += len(day_items)
        if next_item is None and day.date and day.date >= today and day_items:
            first = day_items[0]
            next_item = {
                'day_index': day.day_index,
                'title': first.title,
                'start_time': first.start_time,
            }
    if next_item is None and items_count:
        first_day = days_qs.first()
        first_items = list(first_day.items.all().order_by('start_time')) if first_day else []
        if first_items:
            next_item = {
                'day_index': first_day.day_index,
                'title': first_items[0].title,
                'start_time': first_items[0].start_time,
            }

    expenses_list = list(trip.expenses.all())
    spent = sum(e.amount for e in expenses_list)
    category_totals = {}
    for e in expenses_list:
        label = e.get_category_display()
        category_totals[label] = category_totals.get(label, Decimal('0')) + e.amount
    top_category = None
    if category_totals:
        label, amount = max(category_totals.items(), key=lambda kv: kv[1])
        top_category = {'label': label, 'amount': amount}

    next_reservation = (
        trip.reservations.filter(start_date__gte=today).order_by('start_date').first()
        or trip.reservations.order_by('-start_date').first()
    )

    has_budget = bool(trip.budget)
    overview = {
        'days_count': trip.days.count(),
        'items_count': items_count,
        'next_item': next_item,
        'spent': spent,
        'budget': trip.budget,
        'has_budget': has_budget,
        'spent_pct': min(100, int(float(spent) / float(trip.budget) * 100)) if has_budget else 0,
        'over_budget': has_budget and spent > trip.budget,
        'top_category': top_category,
        'reservations_count': trip.reservations.count(),
        'next_reservation': next_reservation,
        'documents_count': trip.documents.count(),
        'last_document': trip.documents.order_by('-uploaded_at').first(),
    }

    # Mostrar enlace de la ultima invitación creada en este viaje (una sola vez)
    last_invite = None
    pending = request.session.get('last_invite')
    if pending and pending.get('trip_pk') == trip.pk:
        last_invite = pending
        del request.session['last_invite']

    # URL de la página pública (solo si el viaje está publicado y tiene slug)
    public_trip_url = None
    if trip.is_public and trip.public_slug:
        public_trip_url = request.build_absolute_uri(
            reverse('public_trip', args=[trip.public_slug]))

    return render(request, 'trips/trip_detail.html', {
        'trip': trip,
        'role': role,
        'members': members,
        'trip_summary': trip_summary,
        'overview': overview,
        'last_invite': last_invite,
        'public_trip_url': public_trip_url,
    })

@login_required
@require_POST
def trip_share(request, pk):
    """Publica o despublica el viaje (solo el propietario).

    Al publicar se genera un slug único a partir del título + año; al
    despublicar el slug se conserva para que republicar mantenga la URL.
    """
    trip = get_object_or_404(Trip, pk=pk, owner=request.user)
    action = request.POST.get('action', '')
    if action == 'publish':
        if not trip.public_slug:
            trip.public_slug = trip.build_public_slug()
        trip.is_public = True
        messages.success(request, 'Viaje publicado: quien tenga el enlace podrá ver su itinerario.')
    elif action == 'unpublish':
        trip.is_public = False
        messages.success(request, 'El viaje ha vuelto a ser privado.')
    else:
        messages.error(request, 'Acción no reconocida.')
    trip.save(update_fields=['is_public', 'public_slug'])
    return redirect('trip_detail', pk=trip.pk)


@login_required
def trip_edit(request, pk):
    trip = get_object_or_404(Trip, pk=pk, owner=request.user)
    form = TripForm(request.POST or None, instance=trip)
    if request.method == 'POST' and form.is_valid():
        trip = form.save()
        _sync_trip_days(trip)
        messages.success(request, 'Viaje actualizado.')
        return redirect('trip_detail', pk=trip.pk)
    return render(request, 'trips/trip_form.html', {'form': form, 'action': 'Editar viaje', 'trip': trip})


@login_required
def trip_delete(request, pk):
    trip = get_object_or_404(Trip, pk=pk, owner=request.user)
    if request.method == 'POST':
        trip.delete()
        messages.success(request, 'Viaje eliminado.')
        return redirect('trip_list')
    return render(request, 'trips/trip_confirm_delete.html', {'trip': trip})


# Documentos

@login_required
def documents_global(request):
    """Página global de documentos: muestra todos los docs del usuario y permite subir."""
    # Viajes accesibles por el usuario
    owned = Trip.objects.filter(owner=request.user)
    shared = Trip.objects.filter(
        memberships__user=request.user, memberships__status='accepted'
    ).exclude(owner=request.user)
    user_trips = (owned | shared).distinct().order_by('-start_date')

    q = request.GET.get('q', '').strip()
    documents = Document.objects.filter(trip__in=user_trips).select_related('trip', 'uploaded_by')
    if q:
        documents = documents.filter(name__icontains=q)

    form = DocumentForm()
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        trip_pk = request.POST.get('trip_id')
        trip = get_object_or_404(Trip, pk=trip_pk)
        if _check_trip_access(request, trip) and form.is_valid():
            doc = form.save(commit=False)
            doc.trip = trip
            doc.uploaded_by = request.user
            ext = os.path.splitext(doc.file.name)[1].lower()
            mime_map = {
                '.pdf': 'application/pdf',
                '.doc': 'application/msword',
                '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
            }
            doc.mime_type = mime_map.get(ext, 'application/octet-stream')
            doc.save()
            messages.success(request, f'"{doc.name}" subido correctamente.')
            return redirect('documents_global')

    return render(request, 'trips/documents_global.html', {
        'documents': documents,
        'user_trips': user_trips,
        'form': form,
        'q': q,
    })


def _check_trip_access(request, trip):
    is_owner = trip.owner == request.user
    is_member = TripMembership.objects.filter(
        trip=trip, user=request.user, status='accepted'
    ).exists()
    return is_owner or is_member


@login_required
def document_list(request, trip_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    if not _check_trip_access(request, trip):
        messages.error(request, 'No tienes acceso a este viaje.')
        return redirect('trip_list')

    q = request.GET.get('q', '').strip()
    documents = trip.documents.select_related('uploaded_by')
    if q:
        documents = documents.filter(name__icontains=q)

    form = DocumentForm()
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.trip = trip
            doc.uploaded_by = request.user
            # Detectar mime_type por extensión
            ext = os.path.splitext(doc.file.name)[1].lower()
            mime_map = {
                '.pdf': 'application/pdf',
                '.doc': 'application/msword',
                '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
            }
            doc.mime_type = mime_map.get(ext, 'application/octet-stream')
            doc.save()
            messages.success(request, f'"{doc.name}" subido correctamente.')
            return redirect('document_list', trip_pk=trip.pk)

    return render(request, 'trips/document_list.html', {
        'trip': trip,
        'documents': documents,
        'form': form,
        'q': q,
    })


@login_required
def document_delete(request, trip_pk, doc_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    doc = get_object_or_404(Document, pk=doc_pk, trip=trip)
    if doc.uploaded_by != request.user and trip.owner != request.user:
        messages.error(request, 'No puedes eliminar este documento.')
        return redirect('document_list', trip_pk=trip.pk)
    if request.method == 'POST':
        doc.file.delete(save=False)
        doc.delete()
        messages.success(request, 'Documento eliminado.')
    return redirect('documents_global')


# Gastos

def _get_budget_warning(trip):
    if not trip.budget:
        return None

    total_spent = trip.expenses.aggregate(total=Sum('amount'))['total'] or 0
    if total_spent <= trip.budget:
        return None

    over_budget = total_spent - trip.budget
    return f'Has superado el presupuesto de este viaje por {over_budget:.2f} {trip.currency}.'

@login_required
def expenses_global(request):
    """Página global de gastos: muestra todos los gastos del usuario agrupados por viaje."""
    owned = Trip.objects.filter(owner=request.user)
    shared = Trip.objects.filter(
        memberships__user=request.user, memberships__status='accepted'
    ).exclude(owner=request.user)
    user_trips = (owned | shared).distinct().order_by('-start_date')

    if request.method == 'POST':
        trip_pk = request.POST.get('trip_id')
        trip = get_object_or_404(Trip, pk=trip_pk)
        form = ExpenseForm(request.POST, trip=trip)
        if _check_trip_access(request, trip) and form.is_valid():
            expense = form.save(commit=False)
            expense.trip = trip
            expense.paid_by = request.user
            expense.save()
            messages.success(request, 'Gasto añadido.')
            budget_warning = _get_budget_warning(trip)
            if budget_warning:
                messages.warning(request, budget_warning)
        elif _check_trip_access(request, trip):
            _add_form_error_messages(request, form)
        return redirect('expenses_global')

    q = request.GET.get('q', '').strip()
    expenses = Expense.objects.filter(trip__in=user_trips).select_related('trip', 'paid_by').order_by('-date')
    if q:
        expenses = expenses.filter(Q(concept__icontains=q) | Q(trip__title__icontains=q))

    total = expenses.aggregate(total=Sum('amount'))['total'] or 0

    return render(request, 'trips/expenses_global.html', {
        'expenses': expenses,
        'user_trips': user_trips,
        'total': total,
        'q': q,
    })


@login_required
def expense_list(request, trip_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    if not _check_trip_access(request, trip):
        messages.error(request, 'No tienes acceso a este viaje.')
        return redirect('trip_list')

    expenses = trip.expenses.select_related('paid_by').order_by('-date')
    total = expenses.aggregate(total=Sum('amount'))['total'] or 0

    form = ExpenseForm(trip=trip)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, trip=trip)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.trip = trip
            expense.paid_by = request.user
            expense.save()
            messages.success(request, 'Gasto añadido.')
            budget_warning = _get_budget_warning(trip)
            if budget_warning:
                messages.warning(request, budget_warning)
            return redirect('expense_list', trip_pk=trip.pk)
        _add_form_error_messages(request, form)

    return render(request, 'trips/expense_list.html', {
        'trip': trip,
        'expenses': expenses,
        'total': total,
        'form': form,
    })


@login_required
def expense_edit(request, trip_pk, expense_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    expense = get_object_or_404(Expense, pk=expense_pk, trip=trip)
    if expense.paid_by != request.user and trip.owner != request.user:
        messages.error(request, 'No puedes editar este gasto.')
        return redirect('expense_list', trip_pk=trip.pk)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense, trip=trip)
        if form.is_valid():
            form.save()
            messages.success(request, 'Gasto actualizado.')
            budget_warning = _get_budget_warning(trip)
            if budget_warning:
                messages.warning(request, budget_warning)
        else:
            _add_form_error_messages(request, form)
    return redirect('expense_list', trip_pk=trip.pk)


@login_required
def expense_delete(request, trip_pk, expense_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    expense = get_object_or_404(Expense, pk=expense_pk, trip=trip)
    if expense.paid_by != request.user and trip.owner != request.user:
        messages.error(request, 'No puedes eliminar este gasto.')
        return redirect('expense_list', trip_pk=trip.pk)
    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Gasto eliminado.')
    return redirect('expense_list', trip_pk=trip.pk)


# ── Itinerario ──────────────────────────────────────────────────

def _itinerary_map_points(days):
    """Puntos situable para el mapa del viaje (Leaflet): una fila por
    actividad con coordenadas, agrupable por día en el cliente."""
    points = []
    for day in days:
        for item in day.items.all():
            if item.lat is None or item.lng is None:
                continue
            points.append({
                'day': day.pk,
                'dayIndex': day.day_index,
                'pk': item.pk,
                'type': item.item_type,
                'title': item.title,
                'time': item.start_time.strftime('%H:%M') if item.start_time else '',
                'location': item.location_text,
                'lat': float(item.lat),
                'lng': float(item.lng),
            })
    return points


@login_required
def itinerary(request, trip_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    if not _check_trip_access(request, trip):
        messages.error(request, 'No tienes acceso a este viaje.')
        return redirect('trip_list')

    days = _sync_trip_days(trip)

    map_points = _itinerary_map_points(days)

    return render(request, 'trips/itinerary.html', {
        'trip': trip,
        'days': days,
        'map_points': map_points,
    })


@login_required
def itinerary_item_create(request, trip_pk, day_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    day = get_object_or_404(TripDay, pk=day_pk, trip=trip)
    if not _check_trip_access(request, trip):
        return redirect('trip_list')

    if request.method == 'POST':
        item_type = request.POST.get('item_type', 'activity')
        title = request.POST.get('title', '').strip()
        start_time = request.POST.get('start_time') or None
        end_time = request.POST.get('end_time') or None
        location = request.POST.get('location_text', '').strip()
        description = request.POST.get('description', '').strip()
        if title:
            item = ItineraryItem.objects.create(
                day=day,
                item_type=item_type,
                title=title,
                start_time=start_time,
                end_time=end_time,
                location_text=location,
                description=description,
            )
            refresh_item_geo(item, trip.destination)
            messages.success(request, 'Actividad añadida.')
    return redirect('itinerary', trip_pk=trip.pk)


@login_required
def itinerary_item_edit(request, trip_pk, item_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    item = get_object_or_404(ItineraryItem, pk=item_pk, day__trip=trip)
    if not _check_trip_access(request, trip):
        return redirect('trip_list')
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        item_type = request.POST.get('item_type', item.item_type)
        start_time = request.POST.get('start_time') or None
        end_time = request.POST.get('end_time') or None
        location = request.POST.get('location_text', '').strip()
        description = request.POST.get('description', '').strip()
        if title:
            item.title = title
            item.item_type = item_type
            item.start_time = start_time
            item.end_time = end_time
            item.location_text = location
            item.description = description
            item.save()
            refresh_item_geo(item, trip.destination)
            messages.success(request, 'Actividad actualizada.')
    return redirect('itinerary', trip_pk=trip.pk)


@login_required
def itinerary_item_delete(request, trip_pk, item_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    item = get_object_or_404(ItineraryItem, pk=item_pk, day__trip=trip)
    if trip.owner != request.user and not _check_trip_access(request, trip):
        return redirect('trip_list')
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Actividad eliminada.')
    return redirect('itinerary', trip_pk=trip.pk)


# ── Reservas ──────────────────────────────────────────────

@login_required
def reservation_list(request, trip_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    if not _check_trip_access(request, trip):
        messages.error(request, 'No tienes acceso a este viaje.')
        return redirect('trip_list')

    reservations = trip.reservations.order_by('start_date')
    form = ReservationForm(trip=trip)

    if request.method == 'POST':
        form = ReservationForm(request.POST, trip=trip)
        if form.is_valid():
            reservation = form.save(commit=False)
            reservation.trip = trip
            reservation.save()
            messages.success(request, 'Reserva añadida.')
            return redirect('reservation_list', trip_pk=trip.pk)
        _add_form_error_messages(request, form)

    return render(request, 'trips/reservation_list.html', {
        'trip': trip,
        'reservations': reservations,
        'form': form,
    })


@login_required
def reservation_edit(request, trip_pk, reservation_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    reservation = get_object_or_404(Reservation, pk=reservation_pk, trip=trip)
    if trip.owner != request.user and not _check_trip_access(request, trip):
        messages.error(request, 'No tienes permiso.')
        return redirect('reservation_list', trip_pk=trip.pk)
    if request.method == 'POST':
        form = ReservationForm(request.POST, instance=reservation, trip=trip)
        if form.is_valid():
            form.save()
            messages.success(request, 'Reserva actualizada.')
        else:
            _add_form_error_messages(request, form)
    return redirect('reservation_list', trip_pk=trip.pk)


@login_required
def reservation_delete(request, trip_pk, reservation_pk):
    trip = get_object_or_404(Trip, pk=trip_pk)
    reservation = get_object_or_404(Reservation, pk=reservation_pk, trip=trip)
    if trip.owner != request.user and not _check_trip_access(request, trip):
        messages.error(request, 'No tienes permiso.')
        return redirect('reservation_list', trip_pk=trip.pk)
    if request.method == 'POST':
        reservation.delete()
        messages.success(request, 'Reserva eliminada.')
    return redirect('reservation_list', trip_pk=trip.pk)


# ── Invitaciones de miembros ─────────────────────────────────

@login_required
def trip_invite(request, trip_pk):
    trip = get_object_or_404(Trip, pk=trip_pk, owner=request.user)
    if request.method == 'POST':
        form = InviteForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            # Evitar invitar al owner o a alguien ya miembro/invitado
            already_member = TripMembership.objects.filter(
                trip=trip, user__email=email, status='accepted'
            ).exists()
            if email == request.user.email:
                messages.error(request, 'No puedes invitarte a ti mismo.')
            elif already_member:
                messages.warning(request, f'{email} ya es miembro de este viaje.')
            elif TripMembership.objects.filter(trip=trip, invited_email=email).exists():
                messages.warning(request, f'{email} ya ha sido invitado.')
            else:
                from django.utils import timezone
                from datetime import timedelta
                from django.urls import reverse
                membership = TripMembership.objects.create(
                    trip=trip,
                    invited_email=email,
                    role='invitado',
                    status='pending',
                    expiration=timezone.now() + timedelta(days=7),
                )
                accept_url = request.build_absolute_uri(
                    reverse('trip_accept_invite', args=[membership.token])
                )
                request.session['last_invite'] = {
                    'email': email,
                    'url': accept_url,
                    'trip_pk': trip.pk,
                }
                # Enviar email de invitación
                from django.core.mail import send_mail
                from django.conf import settings as django_settings
                send_mail(
                    subject=f'Te han invitado al viaje "{trip.title}" en PokeTrip',
                    message=(
                        f'Hola,\n\n'
                        f'{request.user.username} te ha invitado a unirte al viaje "{trip.title}" en PokeTrip.\n\n'
                        f'Acepta la invitación haciendo clic en el siguiente enlace:\n{accept_url}\n\n'
                        f'Este enlace expirará en 7 días.\n\n'
                        f'— El equipo de PokeTrip'
                    ),
                    from_email=django_settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    fail_silently=True,
                )
                messages.success(request, f'Invitación enviada a {email}.')
    return redirect('trip_detail', pk=trip.pk)


def trip_accept_invite(request, token):
    """Acepta una invitación a un viaje a través del token."""
    from django.utils import timezone
    membership = get_object_or_404(TripMembership, token=token, status='pending')

    if membership.expiration and membership.expiration < timezone.now():
        messages.error(request, 'Esta invitación ha expirado.')
        return redirect('login')

    if not request.user.is_authenticated:
        return redirect(f'/accounts/login/?next=/trips/invite/{token}/accept/')

    if membership.trip.owner == request.user:
        messages.error(request, 'Eres el propietario de este viaje, no necesitas unirte.')
        return redirect('trip_detail', pk=membership.trip.pk)

    if TripMembership.objects.filter(trip=membership.trip, user=request.user, status='accepted').exists():
        messages.warning(request, 'Ya eres miembro de este viaje.')
        return redirect('trip_detail', pk=membership.trip.pk)

    membership.user = request.user
    membership.status = 'accepted'
    membership.save()
    messages.success(request, f'¡Te has unido a {membership.trip.title}!')
    return redirect('trip_detail', pk=membership.trip.pk)


@login_required
def trip_remove_member(request, trip_pk, membership_pk):
    trip = get_object_or_404(Trip, pk=trip_pk, owner=request.user)
    membership = get_object_or_404(TripMembership, pk=membership_pk, trip=trip)
    if membership.role == 'owner':
        messages.error(request, 'No puedes eliminar al propietario.')
        return redirect('trip_detail', pk=trip.pk)
    if request.method == 'POST':
        membership.delete()
        messages.success(request, 'Miembro eliminado del viaje.')
    return redirect('trip_detail', pk=trip.pk)


# API endpoints para IA

@login_required
def api_user_trips(request):
    """Devuelve los viajes del usuario en JSON para el modal IA."""
    owned = Trip.objects.filter(owner=request.user)
    shared = Trip.objects.filter(
        memberships__user=request.user, memberships__status='accepted'
    ).exclude(owner=request.user)
    trips = (owned | shared).distinct().order_by('-start_date').values('id', 'title', 'destination')
    return JsonResponse({'trips': list(trips)})


@login_required
def api_ia_generate(request, trip_pk):
    """Genera sugerencias de itinerario basadas en el destino y estilo del viaje."""
    trip = get_object_or_404(Trip, pk=trip_pk)
    if not _check_trip_access(request, trip):
        return JsonResponse({'error': 'Sin acceso'}, status=403)

    style = request.GET.get('style', 'cultural')

    # Sugerencias predefinidas por estilo (sin depéndencia de API externa)
    suggestions_map = {
        'cultural': [
            {'title': f'Visita al museo principal de {trip.destination}', 'item_type': 'activity', 'start_time': '10:00'},
            {'title': f'Paseo por el casco histórico de {trip.destination}', 'item_type': 'activity', 'start_time': '15:00'},
            {'title': 'Cena en restaurante local tradicional', 'item_type': 'meal', 'start_time': '20:00'},
            {'title': 'Visita a mercado de artés local', 'item_type': 'activity', 'start_time': '12:00'},
            {'title': 'Tour guiado por monumentos históricos', 'item_type': 'activity', 'start_time': '09:00'},
        ],
        'adventure': [
            {'title': f'Excursión de senderismo en {trip.destination}', 'item_type': 'activity', 'start_time': '08:00'},
            {'title': 'Actividad de deportes de aventura', 'item_type': 'activity', 'start_time': '11:00'},
            {'title': 'Almuerzo en la naturaleza', 'item_type': 'meal', 'start_time': '13:30'},
            {'title': 'Ruta en bicicleta por los alrededores', 'item_type': 'activity', 'start_time': '16:00'},
            {'title': 'Cena y descanso en alojamiento rural', 'item_type': 'meal', 'start_time': '20:00'},
        ],
        'beach': [
            {'title': 'Mañana en la playa', 'item_type': 'activity', 'start_time': '10:00'},
            {'title': 'Alquiler de barco o kayak', 'item_type': 'activity', 'start_time': '12:00'},
            {'title': 'Comida de marisco en chiringuito', 'item_type': 'meal', 'start_time': '14:00'},
            {'title': 'Snorkel o buceo', 'item_type': 'activity', 'start_time': '16:30'},
            {'title': 'Puesta de sol y cena en el paseo maritimo', 'item_type': 'meal', 'start_time': '20:30'},
        ],
        'gastronomy': [
            {'title': 'Desayuno en café local destacado', 'item_type': 'meal', 'start_time': '09:00'},
            {'title': 'Tour gastronómico por el mercado central', 'item_type': 'activity', 'start_time': '11:00'},
            {'title': 'Cata de vinos o cervezas artesanales', 'item_type': 'activity', 'start_time': '13:00'},
            {'title': 'Clase de cocina local', 'item_type': 'activity', 'start_time': '16:00'},
            {'title': 'Cena en restaurante con estrella Michelin o destacado', 'item_type': 'meal', 'start_time': '21:00'},
        ],
        'city': [
            {'title': f'Tour en autobús turístico por {trip.destination}', 'item_type': 'activity', 'start_time': '10:00'},
            {'title': 'Visita a zona de compras y tiendas locales', 'item_type': 'activity', 'start_time': '13:00'},
            {'title': 'Almuerzo en food court o mercado gourmet', 'item_type': 'meal', 'start_time': '14:30'},
            {'title': 'Visita a barrio de moda o arte callejero', 'item_type': 'activity', 'start_time': '17:00'},
            {'title': 'Cena y ambiente nocturno', 'item_type': 'meal', 'start_time': '21:00'},
        ],
    }

    suggestions = suggestions_map.get(style, suggestions_map['cultural'])
    return JsonResponse({'suggestions': suggestions, 'trip': {'id': trip.pk, 'title': trip.title}})


def _sse_event(payload):
    """Formatea un evento SSE para el streaming del chat IA."""
    return f'data: {json.dumps(payload, ensure_ascii=False)}\n\n'


def _ia_extra_kwargs():
    """Parámetros extra para la API de IA según la configuración.

    'reasoning_effort' solo se envía con proveedores propios (QDIV0_API_BASE),
    ya que la API oficial de OpenAI lo rechazaría en modelos no reasoning.
    """
    from django.conf import settings as django_settings
    extra = {}
    effort = getattr(django_settings, 'QDIV0_REASONING_EFFORT', '')
    if effort and getattr(django_settings, 'QDIV0_API_BASE', ''):
        extra['extra_body'] = {'reasoning_effort': effort}
    return extra


_IA_CLIENT_CACHE = {'client': None, 'key': None, 'base': None}


def _ia_client():
    """Cliente OpenAI reutilizado entre peticiones.

    Recrear el cliente por mensaje obliga a un nuevo handshake TLS con el
    proveedor (~200-300 ms de latencia evitable). Se invalida si cambian
    la clave o el endpoint.
    """
    from django.conf import settings as django_settings
    key = getattr(django_settings, 'QDIV0_API_KEY', '')
    base = getattr(django_settings, 'QDIV0_API_BASE', '') or None
    cache = _IA_CLIENT_CACHE
    if cache['client'] is None or cache['key'] != key or cache['base'] != base:
        from openai import OpenAI
        cache['client'] = OpenAI(api_key=key, base_url=base)
        cache['key'] = key
        cache['base'] = base
    return cache['client']


def _ia_stream_sse(client, messages_list, ia_model, parse_payload, done_event, on_done=None):
    """Generador SSE común a los dos chats IA.

    - Emite {'text': ...} con el texto visible, reteniendo los últimos
      8 caracteres por si el marcador ```json se parte entre chunks.
    - El bloque ```json final NO se muestra al usuario: se parsea con
      parse_payload(buf) y done_event(payload) decide el evento final.
    - on_done(reply, payload) se invoca al terminar (p. ej. para guardar
      el registro AIGeneration).
    """
    full_reply = ''
    pending = ''
    in_json = False
    json_buf = ''
    try:
        stream = client.chat.completions.create(
            model=ia_model,
            messages=messages_list,
            max_tokens=2000,
            temperature=0.4,
            stream=True,
            **_ia_extra_kwargs(),
        )
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta.content or ''
            if not delta:
                continue
            if in_json:
                # El bloque JSON no se muestra: se recoge para las tarjetas
                json_buf += delta
                if json_buf.rstrip().endswith('```'):
                    in_json = False
                continue
            pending += delta
            marker_idx = pending.find('```json')
            if marker_idx != -1:
                cut = pending[:marker_idx]
                if cut:
                    full_reply += cut
                    yield _sse_event({'text': cut})
                # El resto del chunk (después del marcador) pertenece al JSON:
                # si no se recoge aquí, se perdería cuando el modelo manda
                # marcador + JSON completo en un solo chunk.
                rest = pending[marker_idx + len('```json'):]
                pending = ''
                in_json = True
                if rest:
                    json_buf += rest
                    if json_buf.rstrip().endswith('```'):
                        in_json = False
                continue
            # Retener los últimos 8 chars por si el marcador se parte
            if len(pending) > 8:
                safe = pending[:-8]
                pending = pending[-8:]
                full_reply += safe
                yield _sse_event({'text': safe})
        if not in_json and pending:
            full_reply += pending
            yield _sse_event({'text': pending})

        payload = parse_payload(json_buf) if json_buf.strip() else None
        if on_done:
            try:
                on_done(full_reply.strip(), payload)
            except Exception:
                pass
        yield _sse_event(done_event(payload))
    except Exception as e:
        yield _sse_event({'error': f'Error IA: {str(e)}'})


@login_required
def api_ia_chat(request, trip_pk):
    """Chatbot IA: recibe un mensaje y devuelve la respuesta en streaming (SSE)."""
    from django.conf import settings as django_settings
    import re as _re

    trip = get_object_or_404(Trip, pk=trip_pk)
    if not _check_trip_access(request, trip):
        return JsonResponse({'error': 'Sin acceso'}, status=403)
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)

    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'JSON inválido'}, status=400)

    message = data.get('message', '').strip()
    history = data.get('history', [])
    image_base64 = data.get('image_base64', '')
    image_mime = data.get('image_mime', 'image/jpeg')
    if not message and not image_base64:
        return JsonResponse({'error': 'Mensaje vacío'}, status=400)
    if not message:
        message = 'Describe lo que ves en esta imagen.'

    api_key = getattr(django_settings, 'QDIV0_API_KEY', '')
    if not api_key or api_key.startswith('sk-pon'):
        return JsonResponse({'error': 'API key de IA no configurada (QDIV0_API_KEY). Añade tu clave en .env'}, status=503)

    try:
        client = _ia_client()

        ia_model = getattr(django_settings, 'QDIV0_MODEL', 'gpt-4o-mini')
        total_days = (trip.end_date - trip.start_date).days + 1 if trip.start_date and trip.end_date else 7

        # Build rich trip context 
        # Itinerary
        days_qs = trip.days.prefetch_related('items').order_by('day_index')
        itinerary_lines = []
        for day in days_qs:
            items_for_day = day.items.all().order_by('start_time')
            if items_for_day:
                items_str = ', '.join(
                    f"{it.start_time.strftime('%H:%M') if it.start_time else '?'} {it.title}"
                    + (f" ({it.location_text})" if it.location_text else '')
                    for it in items_for_day
                )
                itinerary_lines.append(f"  Día {day.day_index} ({day.date}): {items_str}")
            else:
                itinerary_lines.append(f"  Día {day.day_index} ({day.date}): sin actividades planificadas")
        itinerary_block = '\n'.join(itinerary_lines[:30]) if itinerary_lines else '  (itinerario vacío)'

        # Expenses (el total suma TODOS; el bloque mostrado se trunca para
        # mantener el prompt corto y la primera respuesta rápida)
        expenses_qs = trip.expenses.all().order_by('-date')
        total_spent = sum(e.amount for e in expenses_qs)
        expense_lines = [
            f"  {e.date} | {e.get_category_display()} | {e.concept} | {e.amount} {e.currency}"
            for e in expenses_qs[:25]
        ]
        expenses_block = '\n'.join(expense_lines) if expense_lines else '  (ningún gasto registrado)'
        budget_info = f"{trip.budget} {trip.currency}" if trip.budget else 'no definido'
        remaining = (trip.budget - total_spent) if trip.budget else None
        remaining_str = f"{remaining:.2f} {trip.currency}" if remaining is not None else 'desconocido'

        # Documents
        docs_qs = trip.documents.all().order_by('-uploaded_at')
        docs_block = '\n'.join(
            f"  {d.name} (subido el {d.uploaded_at.strftime('%d/%m/%Y')})"
            for d in docs_qs[:10]
        ) if docs_qs else '  (ningún documento subido)'

        # Reservations
        reservations_qs = trip.reservations.all().order_by('start_date')
        res_lines = [
            f"  {r.get_reservation_type_display()} | {r.provider}"
            + (f" | del {r.start_date} al {r.end_date}" if r.start_date else '')
            + (f" | localizador: {r.locator}" if r.locator else '')
            for r in reservations_qs[:10]
        ]
        reservations_block = '\n'.join(res_lines) if res_lines else '  (ninguna reserva guardada)'

        # Recomendaciones reales de dónde comer (Foursquare): solo cuando el
        # usuario pregunta por comida; sin clave o con error de API, bloque vacío
        # y el asistente responde con lo de siempre.
        from .places import is_eat_intent, recommendations_block
        food_block = recommendations_block(trip) if is_eat_intent(message) else ''
        food_section = ''
        if food_block:
            food_section = (
                '\n' + food_block + '\n\n'
                'Cuando el usuario pregunte dónde comer, recomienda 3-5 de estas opciones '
                'citando su nota y su número de reseñas; si menciona una zona, calle o barrio, '
                'prioriza las que encajen por dirección. Puedes terminar con el bloque JSON de '
                'siempre (item_type "meal") para que el usuario las añada al itinerario.'
            )

        system_prompt = f"""Eres el asistente IA integrado en PokeTrip, la web de planificación de viajes.
Conoces la web de memoria: el usuario tiene su Dashboard con tarjetas de viajes, el Itinerario se organiza por días y horas, los Gastos llevan presupuesto y categorías, hay Documentos (billetes, pasaportes), Reservas (hotel, vuelo, transporte) e Invitaciones para compartir el viaje con amigos.
El usuario está dentro del viaje "{trip.title}" a {trip.destination}, del {trip.start_date} al {trip.end_date} ({total_days} días). Estilo: {trip.travel_style or 'no especificado'}.

A continuación tienes toda la información real de este viaje. Úsala para responder con precisión:

ITINERARIO ACTUAL:
{itinerary_block}

GASTOS REGISTRADOS (total gastado: {total_spent:.2f} {trip.currency} / presupuesto: {budget_info} / restante: {remaining_str}):
{expenses_block}

DOCUMENTOS SUBIDOS:
{docs_block}

RESERVAS:
{reservations_block}
{food_section}
CÓMO RESPONDER (importante):
- Siempre en español, con tono cercano y directo.
- Sé BREVE: responde en pocas frases o en una lista corta; nada de rollos largos salvo que pidan detalle.
- Si el usuario pregunta cómo hacer algo en la web, dile en qué sección (Dashboard, Itinerario, Gastos, Documentos, Reservas, Invitar).
- Cuando el usuario pida un itinerario o actividades concretas, incluye AL FINAL de tu respuesta (sin texto después) este bloque JSON:
```json
[{{"day": 1, "title": "Nombre", "item_type": "activity", "start_time": "10:00", "location_text": "Lugar"}}]
```
  Tipos válidos: activity, transport, meal, accommodation, other. La web lo convertirá en tarjetas que el usuario puede añadir al itinerario con un clic.
- Para preguntas generales responde solo en texto sin JSON."""

        messages_list = [{"role": "system", "content": system_prompt}]
        for h in history[-8:]:
            if h.get('role') in ('user', 'assistant') and h.get('content'):
                messages_list.append({"role": h['role'], "content": h['content']})
        if image_base64:
            user_content = [
                {"type": "text", "text": message},
                {"type": "image_url", "image_url": {"url": f"data:{image_mime};base64,{image_base64}"}},
            ]
        else:
            user_content = message
        messages_list.append({"role": "user", "content": user_content})

        def parse_items(buf):
            json_match = _re.search(r'\[.*\]', buf, _re.DOTALL)
            if json_match:
                try:
                    items = json.loads(json_match.group(0))
                    return items if isinstance(items, list) else []
                except Exception:
                    return []
            return []

        def on_done(reply, items):
            AIGeneration.objects.create(
                trip=trip,
                parameters={
                    'model': ia_model,
                    'has_image': bool(image_base64),
                    'history_length': len(history),
                },
                prompt=message,
                response={'reply': reply, 'items': items or []},
            )

        response = StreamingHttpResponse(
            _ia_stream_sse(
                client, messages_list, ia_model, parse_items,
                lambda items: {'done': True, 'items': items or []},
                on_done,
            ),
            content_type='text/event-stream',
        )
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        return response

    except Exception as e:
        return JsonResponse({'error': f'Error IA: {str(e)}'}, status=500)

@login_required
def api_ia_chat_general(request):
    """Chatbot IA general: sin viaje específico, conversación libre."""
    from django.conf import settings as django_settings
    import re as _re

    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)

    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'JSON inválido'}, status=400)

    message = data.get('message', '').strip()
    history = data.get('history', [])
    image_base64 = data.get('image_base64', '')
    image_mime = data.get('image_mime', 'image/jpeg')
    if not message and not image_base64:
        return JsonResponse({'error': 'Mensaje vacío'}, status=400)
    if not message:
        message = 'Describe lo que ves en esta imagen.'

    api_key = getattr(django_settings, 'QDIV0_API_KEY', '')
    if not api_key or api_key.startswith('sk-pon'):
        return JsonResponse({'error': 'API key de IA no configurada (QDIV0_API_KEY).'}, status=503)

    try:
        client = _ia_client()
        ia_model = getattr(django_settings, 'QDIV0_MODEL', 'gpt-4o-mini')

        # Viajes del usuario (propios + compartidos) para que el asistente
        # pueda proponer crear viajes o añadir actividades al itinerario.
        user_trips = Trip.objects.filter(
            Q(owner=request.user) | Q(members=request.user)
        ).distinct().order_by('-start_date')[:10]
        if user_trips:
            trips_block = '\n'.join(
                f"- id={t.pk} | {t.title} | {t.destination} | {t.start_date} → {t.end_date} | moneda={t.currency}"
                for t in user_trips
            )
        else:
            trips_block = '(el usuario aún no tiene viajes)'

        system_prompt = (
            "Eres el asistente IA integrado en PokeTrip, la web de planificación de viajes.\n"
            "Responde siempre en español, con tono cercano, directo y MUY breve (pocas frases o una lista corta).\n"
            "Puedes ayudar con destinos, consejos de viaje, actividades, gastronomía y presupuestos.\n"
            "\n"
            "VIAJES DEL USUARIO EN PokeTrip (usa sus ids reales):\n\n" + f"{trips_block}\n\n"
            "REGLA DE ORO — LAS ACCIONES LAS EJECUTA LA WEB, TÚ LAS PROPONES:\n"
            "Tú NO puedes crear nada por ti mismo. La única forma de que la web cree un viaje o añada actividades "
            "al itinerario es que tu respuesta TERMINE con un bloque ```json (y nada después).\n"
            "\n"
            "1) Si el usuario pide un viaje NUEVO (crear, planificar, organizar unas vacaciones…), tu respuesta "
            "DEBE terminar con este bloque, con datos reales y fechas YYYY-MM-DD:\n"
            "```json\n"
            '{"action": "create_trip", "title": "Viaje a Tokio", "destination": "Tokio, Japón", "start_date": "2027-04-05", "end_date": "2027-04-12", "travel_style": "city"}\n'
            "```\n"
            "travel_style válido: adventure, cultural, beach, city, nature, other. Si no da fechas, propón unas lógicas.\n"
            "EJEMPLO — usuario: \"quiero un viaje a Tokio en abril\" → tu respuesta: \"¡Genial! Te dejo el viaje de 7 días "
            "propuesto, pulsa Crear viaje y podrás editararlo. (NO digas 'ya lo he creado': la web lo crea al pulsar el botón)\" "
            "seguido del bloque json.\n"
            "\n"
            "2) Si el usuario pide añadir actividades al itinerario de UNO de sus viajes listados arriba (cuando se sepa "
            "cuál), tu respuesta DEBE terminar con:\n"
            "```json\n"
            '{"action": "add_items", "trip_id": 12, "items": [{"day": 1, "title": "Torre de Belém", "item_type": "activity", "start_time": "10:00", "location_text": "Belém"}]}\n'
            "```\n"
            "Tipos: activity, transport, meal, accommodation, other. 'day' entre 1 y el número de días del viaje.\n"
            "\n"
            "3) Añadir GASTOS a un viaje (presupuesto, vuelos, hotel, comidas…) → termina con:\n"
            "```json\n"
            '{"action": "add_expenses", "trip_id": 12, "expenses": [{"concept": "Vuelo ida", "category": "transport", "amount": 320.5, "currency": "EUR", "date": "2027-04-05", "notes": ""}]}\n'
            "```\n"
            "Categorías: transport, accommodation, food, activities, other. amount > 0 (usa la moneda del viaje), date YYYY-MM-DD.\n"
            "\n"
            "4) Añadir RESERVAS (vuelos, hotel, coche…) → termina con:\n"
            "```json\n"
            '{"action": "add_reservations", "trip_id": 12, "reservations": [{"reservation_type": "flight", "provider": "Iberia", "locator": "AB1234", "start_date": "2027-04-05", "end_date": "2027-04-12", "notes": ""}]}\n'
            "```\n"
            "Tipos: flight, hotel, car, activity, other. Si no sabes locator/fechas, omite esos campos.\n"
            "\n"
            "5) Añadir DOCUMENTOS (lista de cosas que debe llevar/aportar: pasaporte, seguro, visado…) → termina con:\n"
            "```json\n"
            '{"action": "add_documents", "trip_id": 12, "documents": [{"name": "Pasaporte"}, {"name": "Seguro de viaje"}]}\n'
            "```\n"
            "Los documentos se crean sin archivo; el usuario subirá el PDF después desde la página del viaje.\n"
            "\n"
            "En 2-5: si hay varios viajes y no queda claro a cuál se refiere, pregunta (sin JSON). "
            "Nunca digas 'ya lo he creado': la web lo crea cuando el usuario pulsa el botón de la tarjeta.\n"
            "6) Si no tiene viajes y pide cualquier acción, dile que cree uno primero (regla 1).\n"
            "7) Cualquier otra pregunta: responde SOLO con texto, sin ningún bloque JSON."
        )

        messages_list = [{"role": "system", "content": system_prompt}]
        for h in history[-8:]:
            if h.get('role') in ('user', 'assistant') and h.get('content'):
                messages_list.append({"role": h['role'], "content": h['content']})
        if image_base64:
            user_content = [
                {"type": "text", "text": message},
                {"type": "image_url", "image_url": {"url": f"data:{image_mime};base64,{image_base64}"}},
            ]
        else:
            user_content = message
        messages_list.append({"role": "user", "content": user_content})

        def parse_action(buf):
            json_match = _re.search(r'\{.*\}', buf, _re.DOTALL)
            if json_match:
                try:
                    obj = json.loads(json_match.group(0))
                    return obj if isinstance(obj, dict) else None
                except Exception:
                    return None
            return None

        def done_event(payload):
            if not payload:
                return {'done': True, 'items': []}
            action = payload.get('action')
            if action == 'create_trip':
                return {'done': True, 'items': [], 'proposal': payload}
            if action == 'add_items':
                items = payload.get('items') or []
                if not isinstance(items, list):
                    items = []
                return {'done': True, 'items': items, 'trip_id': payload.get('trip_id')}
            if action in ('add_expenses', 'add_reservations', 'add_documents'):
                # La propuesta completa viaja en 'proposal'; el frontend
                # pinta la tarjeta correspondiente y la confirma con un clic.
                return {
                    'done': True,
                    'items': [],
                    'trip_id': payload.get('trip_id'),
                    'proposal': payload,
                }
            return {'done': True, 'items': []}

        response = StreamingHttpResponse(
            _ia_stream_sse(client, messages_list, ia_model, parse_action, done_event),
            content_type='text/event-stream',
        )
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        return response

    except Exception as e:
        return JsonResponse({'error': f'Error IA: {str(e)}'}, status=500)


@login_required
def api_ia_add_items(request, trip_pk):
    """Añade items de itinerario generados por IA al viaje."""
    trip = get_object_or_404(Trip, pk=trip_pk)
    if not _check_trip_access(request, trip):
        return JsonResponse({'error': 'Sin acceso'}, status=403)
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)

    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'JSON inválido'}, status=400)

    items = data.get('items', [])

    _sync_trip_days(trip)

    added = 0
    for item_data in items:
        day_index = item_data.get('day', 1)
        day = trip.days.filter(day_index=day_index).first() or trip.days.order_by('day_index').first()
        if day:
            ItineraryItem.objects.create(
                day=day,
                title=item_data.get('title', 'Actividad'),
                item_type=item_data.get('item_type', 'activity'),
                start_time=item_data.get('start_time') or None,
                location_text=item_data.get('location_text', ''),
            )
            added += 1

    return JsonResponse({'added': added, 'itinerary_url': f'/trips/{trip_pk}/itinerary/'})


@login_required
def api_ia_create_trip(request):
    """Crea un viaje propuesto por el asistente IA desde el chat general."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)

    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'JSON inválido'}, status=400)

    from django.utils.dateparse import parse_date
    title = (data.get('title') or '').strip()[:200]
    destination = (data.get('destination') or '').strip()[:200]
    start = parse_date(str(data.get('start_date') or '').strip())
    end = parse_date(str(data.get('end_date') or '').strip())
    style = (data.get('travel_style') or '').strip()
    if style not in [c for c, _ in Trip.TRAVEL_STYLE_CHOICES]:
        style = ''

    if not title or not destination or not start or not end:
        return JsonResponse({'error': 'Faltan datos del viaje (título, destino y fechas)'}, status=400)
    if end < start:
        start, end = end, start
    if (end - start).days > 365:
        return JsonResponse({'error': 'El viaje no puede durar más de un año'}, status=400)

    trip = Trip.objects.create(
        owner=request.user,
        title=title,
        destination=destination,
        start_date=start,
        end_date=end,
        travel_style=style,
    )
    _sync_trip_days(trip)
    TripMembership.objects.create(
        trip=trip,
        user=request.user,
        role='owner',
        status='accepted',
    )
    return JsonResponse({'created': True, 'trip_id': trip.pk, 'trip_url': f'/trips/{trip.pk}/'})


def _ia_decimal(value):
    """Convierte un importe (número o string con coma/punto) a Decimal; None si no es válido."""
    if value is None or isinstance(value, bool):
        return None
    try:
        return Decimal(str(value).replace(',', '.'))
    except (InvalidOperation, ValueError):
        return None


@login_required
def api_ia_add_trip_data(request, trip_pk):
    """Añade al viaje gastos, reservas o documentos propuestos por la IA
    desde el chat general (acción confirmada con un clic en la tarjeta)."""
    trip = get_object_or_404(Trip, pk=trip_pk)
    if not _check_trip_access(request, trip):
        return JsonResponse({'error': 'Sin acceso'}, status=403)
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)

    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'JSON inválido'}, status=400)

    from django.utils.dateparse import parse_date

    # El frontend envía la propuesta tal cual ('action': 'add_expenses'…);
    # también se acepta 'kind' explícito.
    kind = data.get('kind') or str(data.get('action') or '').removeprefix('add_')
    added = 0

    if kind == 'expenses':
        for item in (data.get('expenses') or [])[:50]:
            if not isinstance(item, dict):
                continue
            concept = (item.get('concept') or '').strip()[:200]
            date = parse_date(str(item.get('date') or '').strip())
            amount = _ia_decimal(item.get('amount'))
            if not concept or not date or amount is None or amount <= 0:
                continue
            category = (item.get('category') or '').strip()
            if category not in [c for c, _ in Expense.CATEGORY_CHOICES]:
                category = 'other'
            currency = str(item.get('currency') or trip.currency or 'EUR').strip()[:3].upper()
            Expense.objects.create(
                trip=trip,
                paid_by=request.user,
                category=category,
                concept=concept,
                amount=amount,
                currency=currency,
                date=date,
                notes=(item.get('notes') or '')[:2000],
            )
            added += 1
        target_url = f'/trips/{trip_pk}/expenses/'
    elif kind == 'reservations':
        for item in (data.get('reservations') or [])[:20]:
            if not isinstance(item, dict):
                continue
            provider = (item.get('provider') or '').strip()[:200]
            if not provider:
                continue
            rtype = (item.get('reservation_type') or '').strip()
            if rtype not in [c for c, _ in Reservation.TYPE_CHOICES]:
                rtype = 'other'
            Reservation.objects.create(
                trip=trip,
                reservation_type=rtype,
                provider=provider,
                locator=(item.get('locator') or '').strip()[:100],
                start_date=parse_date(str(item.get('start_date') or '').strip()),
                end_date=parse_date(str(item.get('end_date') or '').strip()),
                notes=(item.get('notes') or '')[:2000],
            )
            added += 1
        target_url = f'/trips/{trip_pk}/reservations/'
    elif kind == 'documents':
        for item in (data.get('documents') or [])[:20]:
            if not isinstance(item, dict):
                continue
            name = (item.get('name') or '').strip()[:200]
            if not name:
                continue
            # Sin archivo: queda como pendiente; el usuario sube el PDF después.
            Document.objects.create(trip=trip, uploaded_by=request.user, name=name)
            added += 1
        target_url = f'/trips/{trip_pk}/documents/'
    else:
        return JsonResponse({'error': 'Tipo de datos desconocido'}, status=400)

    if added == 0:
        return JsonResponse({'error': 'Ningún dato válido que añadir'}, status=400)
    return JsonResponse({'added': added, 'url': target_url})


# ─────────────────────────────────────────────────────────────────────────────
# Página pública de viaje (/viaje/<slug>/)
#
# Indexable (index, follow) y pensada para SEO + compartir. Muestra solo
# contenido no sensible: itinerario, gastos agregados por categoría y
# reservas SIN localizador ni notas. Nunca expone documentos, emails,
# nombres de usuario ni localizadores de reserva.
# ─────────────────────────────────────────────────────────────────────────────

# TTL corto: el propietario puede editar el viaje y los cambios se reflejan
# como mucho en 2 minutos (además, ?cache=1 fuerza la versión fresca).
@cache_public_html(ttl=120)
def public_trip(request, slug):
    trip = get_object_or_404(Trip.objects.filter(is_public=True), public_slug=slug)

    days = trip.days.prefetch_related('items').order_by('day_index')
    items_count = 0
    for day in days:
        items_count += len(day.items.all())
    days_count = (trip.end_date - trip.start_date).days + 1

    # Gastos agregados por categoría (nunca el detalle: puede ser personal).
    category_labels = dict(Expense.CATEGORY_CHOICES)
    rows = (
        trip.expenses.values('category')
        .annotate(total=Sum('amount'), count=Count('id'))
        .order_by('-total')
    )
    expense_rows = [
        {'label': category_labels.get(r['category'], r['category']),
         'total': r['total'], 'count': r['count']}
        for r in rows
    ]
    total_spent = sum((r['total'] for r in expense_rows), Decimal('0'))

    has_budget = bool(trip.budget)
    spent_pct = (
        min(100, int(float(total_spent) / float(trip.budget) * 100))
        if has_budget else 0
    )

    # Reservas sin datos sensibles: solo tipo, proveedor y fechas.
    reservations = list(trip.reservations.order_by('start_date')[:8])

    meta_description = (
        f'Itinerario de {days_count} días por {trip.destination}: '
        f'{items_count} actividades, presupuesto y gastos por categoría. '
        'Planificado con PokeTrip.'
    )
    canonical_url = request.build_absolute_uri(
        reverse('public_trip', args=[slug]))

    # JSON-LD: TouristTrip + migas de pan (datos estructurados para Google).
    itinerary_items = []
    for day in days:
        for item in day.items.all()[:10]:
            if len(itinerary_items) >= 40:
                break
            itinerary_items.append({
                '@type': 'ListItem',
                'position': len(itinerary_items) + 1,
                'item': {'@type': 'Place', 'name': item.title},
            })
    from .covers import cover_for
    from django.templatetags.static import static as static_url
    ld_payload = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'TouristTrip',
                'name': trip.title,
                'description': meta_description,
                'url': canonical_url,
                'image': request.build_absolute_uri(static_url(cover_for(trip))),
                'itinerary': {
                    '@type': 'ItemList',
                    'numberOfItems': len(itinerary_items),
                    'itemListElement': itinerary_items,
                } if itinerary_items else None,
            },
            {
                '@type': 'BreadcrumbList',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': 'PokeTrip',
                     'item': request.build_absolute_uri(reverse('home'))},
                    {'@type': 'ListItem', 'position': 2, 'name': trip.title},
                ],
            },
        ],
    }
    # Limpia None para no emitir claves vacías en el JSON-LD.
    trip_ld = {k: v for k, v in ld_payload['@graph'][0].items() if v is not None}
    ld_payload['@graph'][0] = trip_ld

    return render(request, 'trips/public_trip.html', {
        'trip': trip,
        'days': days,
        'days_count': days_count,
        'items_count': items_count,
        'expense_rows': expense_rows,
        'total_spent': total_spent,
        'has_budget': has_budget,
        'spent_pct': spent_pct,
        'reservations': reservations,
        'meta_description': meta_description,
        'canonical_url': canonical_url,
        'ld_json': _ld_script(ld_payload),
    })


# ─────────────────────────────────────────────────────────────────────────────
# Guías de destino (/guias/ y /guias/<slug>/) — contenido público indexable
# ─────────────────────────────────────────────────────────────────────────────

from .guides import GUIDES, get_guide  # noqa: E402


def example_public_trip():
    """Viaje público para el CTA "mira un viaje de ejemplo" de la landing y
    del hub de guías: el más reciente marcado como público con slug."""
    return (Trip.objects.filter(is_public=True)
            .exclude(public_slug__isnull=True)
            .order_by('-start_date')
            .first())


@cache_public_html(ttl=3600)
def guides_index(request):
    """Hub de guías: listado de todas las guías de destino."""
    canonical_url = request.build_absolute_uri(reverse('guides_index'))
    from django.templatetags.static import static as static_url
    ld_payload = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'CollectionPage',
                '@id': canonical_url,
                'name': 'Guías de viaje de PokeTrip',
                'description': (
                    'Guías de viaje prácticas y gratuitas: qué ver, '
                    'presupuesto, transporte y consejos por destino.'
                ),
                'url': canonical_url,
                'inLanguage': 'es',
                'isPartOf': {'@type': 'WebSite', 'name': 'PokeTrip',
                             'url': request.build_absolute_uri(reverse('home'))},
                'mainEntity': {
                    '@type': 'ItemList',
                    'numberOfItems': len(GUIDES),
                    'itemListElement': [
                        {
                            '@type': 'ListItem',
                            'position': i + 1,
                            'url': request.build_absolute_uri(
                                reverse('guide_detail', args=[g['slug']])),
                            'name': g['h1'],
                            'image': request.build_absolute_uri(
                                static_url(g['cover'])),
                        }
                        for i, g in enumerate(GUIDES)
                    ],
                },
            },
            {
                '@type': 'BreadcrumbList',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': 'PokeTrip',
                     'item': request.build_absolute_uri(reverse('home'))},
                    {'@type': 'ListItem', 'position': 2,
                     'name': 'Guías de viaje', 'item': canonical_url},
                ],
            },
        ],
    }
    return render(request, 'trips/guide_index.html', {
        'guides': GUIDES,
        'example_trip': example_public_trip(),
        'canonical_url': canonical_url,
        'ld_json': _ld_script(ld_payload),
        'meta_description': (
            'Guías de viaje prácticas y gratuitas: qué ver, presupuesto, '
            'transporte y consejos por destino. Planifica mejor tu próximo '
            'viaje con PokeTrip.'
        ),
    })


@cache_public_html(ttl=3600)
def guide_detail(request, slug):
    guide = get_guide(slug)
    if guide is None:
        raise Http404('Guía no encontrada')

    # Viaje público de ejemplo enlazado (solo si sigue publicado).
    example = None
    if guide.get('example_trip_slug'):
        trip = Trip.objects.filter(
            is_public=True, public_slug=guide['example_trip_slug']).first()
        if trip:
            example = {
                'title': trip.title,
                'url': request.build_absolute_uri(
                    reverse('public_trip', args=[trip.public_slug])),
            }

    canonical_url = request.build_absolute_uri(
        reverse('guide_detail', args=[slug]))
    from django.templatetags.static import static as static_url

    ld_payload = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'Article',
                'headline': guide['h1'],
                'description': guide['meta_description'],
                'url': canonical_url,
                'image': request.build_absolute_uri(
                    static_url(guide['cover'])),
                'inLanguage': 'es',
                'mainEntityOfPage': canonical_url,
                'author': {'@type': 'Organization', 'name': 'PokeTrip',
                           'url': request.build_absolute_uri(reverse('home'))},
                'publisher': {
                    '@type': 'Organization',
                    'name': 'PokeTrip',
                    'logo': {
                        '@type': 'ImageObject',
                        'url': request.build_absolute_uri(
                            static_url('img/poketrip-social.png')),
                    },
                },
                'isPartOf': {
                    '@type': 'CollectionPage',
                    'name': 'Guías de viaje de PokeTrip',
                    'url': request.build_absolute_uri(reverse('guides_index')),
                },
            },
            {
                '@type': 'FAQPage',
                'mainEntity': [
                    {
                        '@type': 'Question',
                        'name': q,
                        'acceptedAnswer': {'@type': 'Answer', 'text': a},
                    }
                    for q, a in guide['faq']
                ],
            },
            {
                '@type': 'BreadcrumbList',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': 'PokeTrip',
                     'item': request.build_absolute_uri(reverse('home'))},
                    {'@type': 'ListItem', 'position': 2, 'name': 'Guías de viaje',
                     'item': request.build_absolute_uri(reverse('guides_index'))},
                    {'@type': 'ListItem', 'position': 3, 'name': guide['h1']},
                ],
            },
        ],
    }

    related = [get_guide(s) for s in guide['related']]
    related = [g for g in related if g]

    return render(request, 'trips/guide_detail.html', {
        'guide': guide,
        'example': example,
        'related': related,
        'meta_description': guide['meta_description'],
        'canonical_url': canonical_url,
        'ld_json': _ld_script(ld_payload),
    })
