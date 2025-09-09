from django import forms
from .models import Task
from django.contrib.auth.models import User
from django.forms import inlineformset_factory
from .models import Project, ProjectItem

#-------бизнес-процессы--------
from django.contrib.auth import get_user_model
from .models import BusinessProcess, PurchaseRequest
#-------бизнес-процессы--------


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'deadline']


class DelegateTaskForm(forms.ModelForm):
    new_responsible = forms.ModelChoiceField(
        queryset=User.objects.all(),
        label="Новый ответственный",
        required=True
    )

    class Meta:
        model = Task
        fields = ['new_responsible']

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["title", "description", "deadline", "manager"]
        widgets = {
            "deadline": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

class ProjectItemForm(forms.ModelForm):
    assignees = forms.ModelMultipleChoiceField(
        queryset=None, required=False,
        widget=forms.SelectMultiple(attrs={"class": "form-select", "size": 4})
    )
    class Meta:
        model = ProjectItem
        fields = ["title", "deadline", "is_completed", "order"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "deadline": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
        }
    def __init__(self, *args, **kwargs):
        qs = kwargs.pop("assignees_qs", None)
        super().__init__(*args, **kwargs)
        if qs is not None:
            self.fields["assignees"].queryset = qs

ProjectItemFormSet = inlineformset_factory(
    Project, ProjectItem,
    form=ProjectItemForm,
    fields=["title", "deadline", "is_completed", "order"],
    extra=1, can_delete=True
)

#-------бизнес-процессы---------
User = get_user_model()

class BusinessProcessForm(forms.ModelForm):
    class Meta:
        model = BusinessProcess
        fields = ["title", "manager", "deadline", "description"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "required": True}),
            "manager": forms.Select(attrs={"class": "form-select"}),
            "deadline": forms.DateTimeInput(attrs={"type": "datetime-local", "class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }


class PurchaseRequestForm(forms.ModelForm):
    assignees = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={"class": "form-select", "size": 4})
    )

    class Meta:
        model = PurchaseRequest
        fields = ["title", "description", "amount", "supplier", "deadline", "assignees", "stage", "order"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "required": True}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "supplier": forms.TextInput(attrs={"class": "form-control"}),
            "deadline": forms.DateTimeInput(attrs={"type": "datetime-local", "class": "form-control"}),
            "stage": forms.Select(attrs={"class": "form-select"}),
            "order": forms.NumberInput(attrs={"class": "form-control"}),
        }


PurchaseFormSet = inlineformset_factory(
    BusinessProcess, PurchaseRequest,
    form=PurchaseRequestForm,
    extra=1, can_delete=True
)