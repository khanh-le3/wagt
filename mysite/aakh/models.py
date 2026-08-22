from django.db import models
from wagtail.models import Page, Orderable
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, InlinePanel
from datetime import date
from modelcluster.models import ParentalKey, ParentalManyToManyField
import wagtail.images
from wagtail.snippets.models import register_snippet
from django import forms
from taggit.models import TaggedItemBase
from modelcluster.tags import ClusterTaggableManager
from wagtail.search import index


class BlogIndexPage(Page):
    description = RichTextField(blank = True)

    content_panels = Page.content_panels + [
        FieldPanel("description")
    ]
    def get_context(self, request):
        context = super().get_context(request)
        blog_posts = self.get_children().live().order_by("-first_published_at")
        context["blog_posts"] = blog_posts
        return context 

class BlogPostTag(TaggedItemBase):
    content_object = ParentalKey(
        "aakh.BlogPostPage", related_name = "tagged_items", on_delete=models.CASCADE
    )

class BlogPostPage(Page):
    date = models.DateField("Post Date", default = date.today)
    intro = RichTextField(blank = True)
    body = RichTextField(blank = True)
    authors = ParentalManyToManyField("aakh.Author", blank = True)
    tags = ClusterTaggableManager(through=BlogPostTag, blank=True)

    def main_image(self):
        thumbnail_image  = self.image_gallery.first()
        if thumbnail_image:
            return thumbnail_image.image
        else:
            return None

    content_panels = Page.content_panels + [
        FieldPanel("date"),
        FieldPanel("authors", widget = forms.CheckboxSelectMultiple),
        FieldPanel("tags"),
        FieldPanel("intro"),
        FieldPanel("body"),
        InlinePanel("image_gallery", label = "Image Gallery"),
    ]

    search_fields = Page.search_fields + [index.SearchField("intro"), index.SearchField("body")]

class BlogPageImageGallery(Orderable):
    page = ParentalKey(BlogPostPage, related_name = "image_gallery",
                       on_delete=models.CASCADE)
    image = models.ForeignKey(
        'wagtailimages.Image', on_delete=models.CASCADE, related_name='+'
    )
    caption = models.CharField(blank = True, max_length = 250)
    panels = [
        FieldPanel("image"),
        FieldPanel("caption")
    ]

@register_snippet 
class Author(models.Model):
    name = models.CharField(max_length = 100)
    author_image = models.ForeignKey(
        'wagtailimages.Image', on_delete=models.CASCADE, null = True, blank = True)
    panels = [
        FieldPanel("name"),
        FieldPanel("author_image")
    ]

    def __str__(self):
        return self.name

class TagIndexPage(Page):
    def get_context(self, request):
        tag = request.GET.get("tag")
        blog_posts = BlogPostPage.objects.filter(tags__name = tag)

        context = super().get_context(request)
        context["blog_posts"] = blog_posts
        return context