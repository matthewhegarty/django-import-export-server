from django.contrib import admin
from import_export.admin import ImportExportModelAdmin

from .models import Author, Book
from .resources import AuthorResource, BookResource


@admin.register(Book)
class BookAdmin(ImportExportModelAdmin):
    resource_classes = [BookResource]


@admin.register(Author)
class AuthorAdmin(ImportExportModelAdmin):
    resource_classes = [AuthorResource]
