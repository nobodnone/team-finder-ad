from django import forms
from core.constants import GITHUB_URL_PREFIX
from .models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ('name', 'description', 'github_url', 'status')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }

    def clean_github_url(self):
        url = self.cleaned_data.get('github_url')
        if url and not url.startswith(GITHUB_URL_PREFIX):
            raise forms.ValidationError('Введите корректную ссылку на GitHub')
        return url
