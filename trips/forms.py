import os
from django import forms
from .models import Trip, TripMembership, Document, Expense, Reservation


class TripForm(forms.ModelForm):
    class Meta:
        model = Trip
        fields = [
            'title', 'destination', 'start_date', 'end_date',
            'budget', 'currency', 'travel_style',
        ]
        labels = {
            'title': 'Título del viaje',
            'destination': 'Destino',
            'start_date': 'Fecha de inicio',
            'end_date': 'Fecha de fin',
            'budget': 'Presupuesto',
            'currency': 'Moneda',
            'travel_style': 'Estilo de viaje',
        }
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'title': forms.TextInput(attrs={'placeholder': 'p. ej. escapada a Lisboa'}),
            'destination': forms.TextInput(attrs={'placeholder': 'p. ej. Lisboa, Portugal'}),
            'budget': forms.NumberInput(attrs={'placeholder': 'opcional', 'min': '0', 'step': '0.01'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_date')
        end = cleaned_data.get('end_date')
        if start and end and end < start:
            raise forms.ValidationError('La fecha de fin no puede ser anterior a la de inicio.')
        return cleaned_data


class InviteForm(forms.Form):
    email = forms.EmailField(label='Correo electrónico')
    role = forms.ChoiceField(
        choices=[('invitado', 'Invitado')],
        label='Rol',
    )


class DocumentForm(forms.ModelForm):
    ALLOWED_EXTENSIONS = {'.pdf', '.doc', '.docx', '.jpg', '.jpeg', '.png'}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

    def clean_file(self):
        f = self.cleaned_data.get('file')
        if not f:
            return f
        ext = os.path.splitext(f.name)[1].lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            raise forms.ValidationError(
                'Formato no permitido. Solo se aceptan: PDF, DOC, DOCX, JPG, JPEG, PNG.'
            )
        if f.size > self.MAX_FILE_SIZE:
            raise forms.ValidationError('El archivo no puede superar los 10 MB.')
        return f

    class Meta:
        model = Document
        fields = ['name', 'file']


class ExpenseForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.trip = kwargs.pop('trip', None)
        super().__init__(*args, **kwargs)

    def clean_date(self):
        expense_date = self.cleaned_data.get('date')
        if not self.trip or not expense_date:
            return expense_date

        if expense_date < self.trip.start_date or expense_date > self.trip.end_date:
            raise forms.ValidationError(
                'La fecha del gasto debe estar dentro de las fechas del viaje.'
            )

        return expense_date

    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get('date')
        date_end = cleaned_data.get('date_end')
        if date and date_end and date_end < date:
            self.add_error('date_end', 'La fecha de fin no puede ser anterior a la fecha de inicio.')
        return cleaned_data

    class Meta:
        model = Expense
        fields = ['concept', 'amount', 'category', 'currency', 'date', 'date_end', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'date_end': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


class ReservationForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.trip = kwargs.pop('trip', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date and end_date < start_date:
            raise forms.ValidationError('La fecha de fin de la reserva no puede ser anterior a la de inicio.')

        if self.trip:
            for field_name, value in [('start_date', start_date), ('end_date', end_date)]:
                if value and (value < self.trip.start_date or value > self.trip.end_date):
                    raise forms.ValidationError(
                        'Las fechas de la reserva deben estar dentro de las fechas del viaje.'
                    )

        return cleaned_data

    class Meta:
        model = Reservation
        fields = ['reservation_type', 'provider', 'locator', 'start_date', 'end_date', 'notes']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
