import hashlib
import secrets
from django.utils import timezone
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Email required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("is_active", True)
        extra.setdefault('role', User.Role.SUPER_ADMIN)

        if extra.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True")

        if extra.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(email, password, **extra)


class User(AbstractBaseUser,PermissionsMixin):
    class Role(models.TextChoices):
        SUPER_ADMIN = "SUPER_ADMIN","Super Admin"
        COMPANY_ADMIN = "COMPANY_ADMIN","Company Admin"
        MANAGER = "MANAGER","Manager"
        AGENT = "AGENT","Agent"
        CUSTOMER = "CUSTOMER","Customer"

    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150,blank=False)
    last_name = models.CharField(max_length=150,blank=False)
    phone = models.CharField(max_length=10,unique=True)
    company = models.ForeignKey("organization.Company",on_delete=models.PROTECT, null=True,blank=True, related_name="users")
    department = models.ForeignKey("organization.Department",on_delete=models.PROTECT,null=True,blank=True,related_name="users")
    role = models.CharField(max_length=20, choices=Role.choices,default=Role.CUSTOMER)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        ordering = ['email']

    def __str__(self):
        return self.email

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'.strip() or self.email

    def get_short_name(self):
        return self.first_name or self.email

    def get_role(self):
        return self.role


class ApiToken(models.Model):
    """Hashed bearer token for REST API authentication."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="api_tokens")
    name = models.CharField(max_length=80, default="REST API Token")
    token_hash = models.CharField(max_length=64, unique=True, db_index=True)
    prefix = models.CharField(max_length=12)
    is_active = models.BooleanField(default=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} ({self.prefix}...)"

    @classmethod
    def hash_token(cls, raw_token):
        return hashlib.sha256((raw_token or "").encode("utf-8")).hexdigest()

    @classmethod
    def issue_for_user(cls, user, name="REST API Token"):
        raw_token = f"sd_{secrets.token_urlsafe(32)}"
        token = cls.objects.create(
            user=user,
            name=(name or "REST API Token")[:80],
            token_hash=cls.hash_token(raw_token),
            prefix=raw_token[:11],
        )
        return token, raw_token

    @classmethod
    def authenticate(cls, raw_token):
        if not raw_token:
            return None
        digest = cls.hash_token(raw_token)
        token = (
            cls.objects.select_related("user", "user__company", "user__department")
            .filter(token_hash=digest, is_active=True, user__is_active=True)
            .first()
        )
        if not token:
            return None
        token.last_used_at = timezone.now()
        token.save(update_fields=["last_used_at"])
        return token.user