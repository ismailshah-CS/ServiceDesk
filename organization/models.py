from django.conf import settings
from django.db import models

from accounts.models import User


class Company(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['id']
        verbose_name_plural = 'Companies'

    def __str__(self):
        return self.name


class Department(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='departments')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['company', 'name']
        constraints = [models.UniqueConstraint(fields=['company', 'name'], name='unique_department_per_company')]

    def __str__(self):
        return f'{self.name} ({self.company})'


class Team(models.Model):
    department_id = models.ForeignKey(Department,on_delete=models.PROTECT,related_name="teams")
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['department_id', 'name']
        constraints = [models.UniqueConstraint(fields=['department_id', 'name'], name='unique_team_per_department')]

    def __str__(self):
        return f"{self.name} - {self.department_id}"



class TeamMembership(models.Model):
    team = models.ForeignKey(Team,on_delete=models.PROTECT,related_name="team_member_ship")
    user = models.ForeignKey(User,on_delete=models.PROTECT,related_name="team_users")
    designation = models.CharField(max_length=150)
    joined_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['team','user']


    def __str__(self):
        return f"{self.team} - {self.user}"
