from django.db import models

class GitCredentials(models.Model):
    username = models.CharField(max_length=200)
    password = models.CharField(max_length=200)

    def __str__(self):
        return self.username

class Client(models.Model):
    name = models.CharField(max_length=200)
    ip = models.GenericIPAddressField()
    port = models.IntegerField(default=22)
    username = models.CharField(max_length=200)
    password = models.CharField(max_length=200, null=True)
    bench_path = models.CharField(max_length=500)
    site_name = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class App(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class ClientApp(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    app = models.ForeignKey(App, on_delete=models.CASCADE)
    branch = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.client.name} - {self.app.name}"


class Deployment(models.Model):
    STATUS = [
        ("pending", "Pending"),
        ("running", "Running"),
        ("failed", "Failed"),
        ("success", "Success"),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS, default="pending")
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    logs = models.TextField(blank=True)

    def __str__(self):
        return f"{self.client.name} - {self.status}"