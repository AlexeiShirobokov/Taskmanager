# tasks/notifications.py
from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse

def _mail(to_emails, subject, body):
    if not to_emails:
        return
    send_mail(
        subject=subject,
        message=body,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@example.com"),
        recipient_list=list({e for e in to_emails if e}),
        fail_silently=True,  # чтобы UI не падал, даже если почта не настроена
    )

def _user_emails(users_qs):
    return [u.email for u in users_qs if getattr(u, "email", None)]

# --- TASKS ---
def notify_task_updated(task, changed_by):
    """
    Кому шлём: автор, ответственный, все участники (кроме инициатора события).
    """
    users = set()
    if task.creator: users.add(task.creator)
    if task.responsible: users.add(task.responsible)
    for p in task.participants.all():
        users.add(p.user)
    if changed_by in users:
        users.remove(changed_by)

    subject = f"[Задачи] Обновлена: {task.title} #{task.id}"
    body = (
        f"Задача обновлена пользователем: {changed_by.get_full_name() or changed_by.username}\n"
        f"Тема: {task.title}\n"
        f"Срок: {task.deadline}\n"
        f"Ссылка: {reverse('task_detail', args=[task.pk])}"
    )
    _mail(_user_emails(users), subject, body)

def notify_task_completed(task, changed_by):
    users = set()
    if task.creator: users.add(task.creator)
    if task.responsible: users.add(task.responsible)
    for p in task.participants.all():
        users.add(p.user)
    if changed_by in users:
        users.remove(changed_by)
    subject = f"[Задачи] Завершена: {task.title} #{task.id}"
    body = (
        f"Задача отмечена завершённой пользователем {changed_by.get_full_name() or changed_by.username}\n"
        f"Ссылка: {reverse('task_detail', args=[task.pk])}"
    )
    _mail(_user_emails(users), subject, body)

def notify_task_delegated(task, old_resp, new_resp, changed_by):
    users = {u for u in [task.creator, old_resp, new_resp] if u}
    for p in task.participants.all():
        users.add(p.user)
    if changed_by in users:
        users.remove(changed_by)
    subject = f"[Задачи] Делегирована: {task.title} #{task.id}"
    body = (
        f"Ответственный изменён: {old_resp and (old_resp.get_full_name() or old_resp.username)} → "
        f"{new_resp and (new_resp.get_full_name() or new_resp.username)}\n"
        f"Инициатор: {changed_by.get_full_name() or changed_by.username}\n"
        f"Ссылка: {reverse('task_detail', args=[task.pk])}"
    )
    _mail(_user_emails(users), subject, body)

# --- PROJECTS ---
def notify_project_updated(project, changed_by):
    users = set()
    users.add(project.creator)
    if project.manager: users.add(project.manager)
    for m in project.members.select_related("user").all():
        users.add(m.user)
    # исполнители по пунктам чек-листа
    from .models import ProjectItem  # локальный импорт, чтобы избежать циклов
    for it in ProjectItem.objects.filter(project=project).prefetch_related("assignees"):
        for u in it.assignees.all():
            users.add(u)

    if changed_by in users:
        users.remove(changed_by)

    subject = f"[Проекты] Обновлён проект: {project.title} #{project.id}"
    body = (
        f"Изменения внёс: {changed_by.get_full_name() or changed_by.username}\n"
        f"Ссылка: {reverse('project_detail', args=[project.pk])}"
    )
    _mail(_user_emails(users), subject, body)

# --- BUSINESS PROCESS / KANBAN ---
def notify_bp_item_moved(bp, item, old_stage, new_stage, changed_by):
    # участники процесса + исполнители карточки
    users = {m.user for m in bp.members.select_related("user")}
    for u in item.assignees.all():
        users.add(u)
    if changed_by in users:
        users.remove(changed_by)
    subject = f"[БП] {item.title} → {new_stage} (процесс: {bp.title})"
    body = (
        f"Карточка перемещена {changed_by.get_full_name() or changed_by.username}\n"
        f"Было: {old_stage}\nСтало: {new_stage}\n"
        f"Ссылка на доску: {reverse('bp_board', args=[bp.pk])}"
    )
    _mail(_user_emails(users), subject, body)

def notify_bp_message(bp, message):
    changed_by = message.sender
    users = {m.user for m in bp.members.select_related("user")}
    for it in bp.purchases.prefetch_related("assignees").all():
        for u in it.assignees.all():
            users.add(u)
    if changed_by in users:
        users.remove(changed_by)
    subject = f"[БП] Новое сообщение: {bp.title} #{bp.id}"
    body = (
        f"{changed_by.get_full_name() or changed_by.username}: {message.content[:300]}\n"
        f"Ссылка: {reverse('bp_detail', args=[bp.pk])}"
    )
    _mail(_user_emails(users), subject, body)
