from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from siteapp.sitemaps import StaticPagesSitemap
from siteapp.views import robots

sitemaps = {"static": StaticPagesSitemap}
urlpatterns = [
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", robots, name="robots"),
    path("", include("siteapp.urls")),
]
