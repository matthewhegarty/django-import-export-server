from django import forms


class ValidEmptyJSONField(forms.JSONField):
    # https://stackoverflow.com/a/56271722/39296
    empty_values = [None, "", [], ()]
