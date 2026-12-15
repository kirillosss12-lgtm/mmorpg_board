import django_filters
from .models import Response, Post

class ResponseFilter(django_filters.FilterSet):
    class Meta:
        model = Response
        fields = ['post']

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.filters['post'].queryset = Post.objects.filter(author=user)
