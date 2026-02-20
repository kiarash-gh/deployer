from django.shortcuts import render, get_object_or_404, redirect
from .models import Client, ClientApp, Deployment
from .deployer import deploy_client


def client_list(request):
    clients = Client.objects.all()
    return render(request, "core/client_list.html", {"clients": clients})


def deploy_view(request, client_id):
    client = get_object_or_404(Client, id=client_id)
    client_apps = ClientApp.objects.filter(client=client)

    if request.method == "POST":
        selected = request.POST.getlist("apps")
        selected_apps = client_apps.filter(id__in=selected)

        deployment = Deployment.objects.create(client=client)

        deploy_client(client, selected_apps, deployment)

        return redirect("deployment_detail", deployment_id=deployment.id)

    return render(request, "core/deploy.html", {
        "client": client,
        "client_apps": client_apps
    })


def deployment_detail(request, deployment_id):
    deployment = get_object_or_404(Deployment, id=deployment_id)
    return render(request, "core/deployment_detail.html", {
        "deployment": deployment
    })