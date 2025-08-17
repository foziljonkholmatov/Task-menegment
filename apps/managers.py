from django.db import models
from django.utils import timezone
from datetime import timedelta


class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status='active')


class UserManager(SoftDeleteManager):
    def active_users(self):
        return self.get_queryset()

    def by_role(self, role):
        return self.get_queryset().filter(role=role)

    def team_members(self, team):
        return self.get_queryset().filter(teammembership__team=team, teammembership__status='active')

    def recently_joined(self, days=30):
        date_threshold = timezone.now() - timedelta(days=days)
        return self.get_queryset().filter(date_joined__gte=date_threshold)

    def inactive_users(self, days=90):
        date_threshold = timezone.now() - timedelta(days=days)
        return self.get_queryset().filter(last_login__lte=date_threshold)


class ProjectManager(SoftDeleteManager):
    def active_projects(self):
        return self.get_queryset()

    def by_team(self, team):
        return self.get_queryset().filter(team=team)

    def overdue_projects(self):
        return self.get_queryset().filter(deadline__lt=timezone.now())

    def recent_activity(self, days=7):
        date_threshold = timezone.now() - timedelta(days=days)
        return self.get_queryset().filter(task__updated_at__gte=date_threshold).distinct()


class TaskManager(SoftDeleteManager):
    def pending_tasks(self):
        return self.get_queryset().filter(status__in=['pending', 'in_progress'])

    def by_assignee(self, user):
        return self.get_queryset().filter(assignee=user)

    def by_priority(self, priority):
        return self.get_queryset().filter(priority=priority)

    def overdue_tasks(self):
        return self.get_queryset().filter(due_date__lt=timezone.now(), status__in=['pending', 'in_progress'])

    def team_tasks(self, team):
        return self.get_queryset().filter(project__team=team)
