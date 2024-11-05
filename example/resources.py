from import_export.resources import ModelResource

from example.models import Book


class BookResource(ModelResource):

    class Meta:
        model = Book
