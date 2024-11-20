from import_export import fields
from import_export.resources import ModelResource
from import_export.widgets import ForeignKeyWidget
from import_export_extensions.resources import CeleryModelResource

from example.models import Author, Book


class BookResource(CeleryModelResource):

    author = fields.Field(
        column_name="author",
        attribute="author",
        widget=ForeignKeyWidget(Author, field="name"),
    )

    class Meta:
        model = Book
        fields = ("name", "author", "published")
        import_id_fields = ("name",)
        skip_html_diff = True
        use_bulk = True
        clean_model_instances = True


class AuthorResource(ModelResource):
    class Meta:
        model = Author
        fields = ("name",)
        import_id_fields = ("name",)
