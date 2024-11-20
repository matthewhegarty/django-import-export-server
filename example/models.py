from datetime import date

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class AuthorManager(models.Manager):
    """
    Used to enable the get_by_natural_key method.
    NOTE: Manager classes are only required to enable
    using the natural key functionality of ForeignKeyWidget
    """

    def get_by_natural_key(self, name):
        """
        Django pattern function for finding an author by its name
        """
        return self.get(name=name)


class Author(models.Model):
    objects = AuthorManager()

    name = models.CharField(max_length=100)
    birthday = models.DateTimeField(default=timezone.now)

    def natural_key(self):
        """
        Django pattern function for serializing a model by its natural key
        Used only by the ForeignKeyWidget using use_natural_foreign_keys.
        """
        return (self.name,)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "categories"


class BookManager(models.Manager):
    """
    Added to enable get_by_natural_key method
    NOTE: Manager classes are only required to enable
    using the natural key functionality of ForeignKeyWidget
    """

    def get_by_natural_key(self, name, author):
        """
        Django pattern function for returning a book by its natural key
        """
        return self.get(name=name, author=Author.objects.get_by_natural_key(author))


class Book(models.Model):
    objects = BookManager()

    name = models.CharField("Book name", max_length=1024)
    author = models.ForeignKey(Author, blank=True, null=True, on_delete=models.CASCADE)
    author_email = models.EmailField("Author email", max_length=255, blank=True)
    imported = models.BooleanField(default=False)
    published = models.DateField("Published", blank=True, null=True)
    published_time = models.TimeField("Time published", blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    added = models.DateTimeField(blank=True, null=True)

    categories = models.ManyToManyField(Category, blank=True)

    def natural_key(self):
        """
        Django pattern function for serializing a book by its natural key.
        Used only by the ForeignKeyWidget using use_natural_foreign_keys.
        """
        return (self.name,) + self.author.natural_key()

    def full_clean(self, exclude=None, validate_unique=True):
        super().full_clean(exclude, validate_unique)

        # non field specific validation
        if self.published and self.published < date(1800, 1, 1):
            raise ValidationError("book is out of print")

    def __str__(self):
        return self.name
