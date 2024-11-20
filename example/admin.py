from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from import_export_extensions.admin import CeleryImportExportMixin

from .models import Author, Book
from .resources import AuthorResource, BookResource


@admin.register(Book)
class BookAdmin(CeleryImportExportMixin, admin.ModelAdmin):
    resource_class = BookResource


@admin.register(Author)
class AuthorAdmin(ImportExportModelAdmin):
    resource_classes = [AuthorResource]
