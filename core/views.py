from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _


class LoginView(DjangoLoginView):
    def form_invalid(self, form):
        messages.error(self.request, _("The username or password is incorrect. Please try again."))
        return HttpResponseRedirect(self.request.get_full_path())


@login_required
def home(request):
    return redirect("documents:shipment_import")


@login_required
def components_showcase(request):
    return render(request, "dev/components.html")
