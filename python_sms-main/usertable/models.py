from django.db import models
from django.db import models

# Create your models here.
class usertable(models.Model):
    name = models.CharField(max_length=64)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"

    class Meta:
        db_table = 'usertable'
        ordering=['name']


class Query(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    )

    user = models.ForeignKey(usertable, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=128)
    message = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    remark = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_query'
        ordering = ['-created_at']

    def __str__(self):
        user_part = self.user.name if self.user else 'Anonymous'
        return f"{self.title} ({user_part}) - {self.status}"

