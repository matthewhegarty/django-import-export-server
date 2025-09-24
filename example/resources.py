from import_export import fields
from import_export.resources import ModelResource
from import_export.widgets import ForeignKeyWidget

from example.models import Author, Book


class BookResource(ModelResource):

    author = fields.Field(
        column_name="author",
        attribute="author",
        widget=ForeignKeyWidget(Author, field="name"),
    )

    class Meta:
        model = Book
        fields = ("name", "author", "published")
        import_id_fields = ("name",)
        skip_html_diff = False
        use_bulk = True
        clean_model_instances = True


class AuthorResource(ModelResource):
    class Meta:
        model = Author
        fields = ("name",)
        import_id_fields = ("name",)
