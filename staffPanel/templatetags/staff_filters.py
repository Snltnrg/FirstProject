from django import template

register = template.Library()

@register.simple_tag
def url_replace(request, **kwargs):
    query_dict = request.GET.copy()
    
    for key, value in kwargs.items():
        if value is None:
            if key in query_dict:
                del query_dict[key]
        else:
            query_dict[key] = value
    
    return query_dict.urlencode()