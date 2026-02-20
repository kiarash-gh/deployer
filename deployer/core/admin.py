from django.contrib import admin
from .models import GitCredentials, Client, App, ClientApp, Deployment

admin.site.register(GitCredentials)
admin.site.register(Client)
admin.site.register(App)
admin.site.register(ClientApp)
admin.site.register(Deployment)