from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator

from core.constants import PROJECTS_PER_PAGE


def paginate_queryset(queryset, request, per_page=PROJECTS_PER_PAGE, page_param='page'):
    """Возвращает объект страницы пагинатора для переданного queryset."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get(page_param)
    return paginator.get_page(page_number)


def check_project_owner(request, project):
    """Вызывает PermissionDenied, если текущий пользователь не автор проекта."""
    if request.user != project.owner:
        raise PermissionDenied
