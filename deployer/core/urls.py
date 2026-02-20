from django.urls import path
from . import views

urlpatterns = [
    path("", views.client_list, name="client_list"),
    path("deploy/<int:client_id>/", views.deploy_view, name="deploy"),
    path("deployment/<int:deployment_id>/", views.deployment_detail, name="deployment_detail"),
]