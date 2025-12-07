from django import forms
from teaCoffee.models import Product, Productvariant, Article
from django.core.exceptions import ValidationError

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'productname', 'brand', 'slugproduct', 'image', 
            'description', 'structure', 'categoryid', 'countryid', 'tags'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'structure': forms.Textarea(attrs={'rows': 3}),
            'categoryid': forms.Select(attrs={'class': 'form-select'}),
            'countryid': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ['productname', 'brand', 'slugproduct', 'description', 'structure']:
            if field_name in self.fields:
                self.fields[field_name].widget.attrs.update({'class': 'form-control'})
        
        if 'image' in self.fields:
            self.fields['image'].widget.attrs.update({'class': 'form-control'})
        
        if 'tags' in self.fields:
            self.fields['tags'].widget.attrs.update({'class': 'form-control'})
    
    def clean_productname(self):
        productname = self.cleaned_data['productname']
        if len(productname) < 2:
            raise ValidationError('Название товара должно содержать минимум 2 символа')
        return productname

class ProductVariantForm(forms.ModelForm):
    class Meta:
        model = Productvariant
        fields = ['weight', 'price', 'stockquantity', 'sku', 'discount']
        widgets = {
            'weight': forms.NumberInput(),
            'price': forms.NumberInput(attrs={'step': '0.01'}),
            'stockquantity': forms.NumberInput(),
            'discount': forms.NumberInput(),
            'sku': forms.TextInput(),
        }
        labels = {
            'weight': 'Вес (г)',
            'price': 'Цена (₽)',
            'stockquantity': 'Количество на складе',
            'sku': 'Артикул (SKU)',
            'discount': 'Скидка (%)',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

    def clean_weight(self):
        weight = self.cleaned_data['weight']
        if weight <= 0:
            raise ValidationError('Вес должен быть положительным числом')
        if weight > 10000:
            raise ValidationError('Вес не может превышать 10000 г (10 кг)')
        return weight
    
    def clean_price(self):
        price = self.cleaned_data['price']
        if price <= 0:
            raise ValidationError('Цена должна быть положительным числом')
        if price > 1000000:
            raise ValidationError('Цена не может превышать 1 000 000 ₽')
        return price
    
    def clean_stockquantity(self):
        stockquantity = self.cleaned_data['stockquantity']
        if stockquantity < 0:
            raise ValidationError('Количество не может быть отрицательным')
        if stockquantity > 100000:
            raise ValidationError('Количество не может превышать 100 000')
        return stockquantity
    
    def clean_discount(self):
        discount = self.cleaned_data['discount']
        if discount < 0:
            raise ValidationError('Скидка не может быть отрицательной')
        if discount > 100:
            raise ValidationError('Скидка не может превышать 100%')
        return discount
    
    def clean_sku(self):
        sku = self.cleaned_data['sku']

        if Productvariant.objects.filter(sku=sku).exclude(pk=self.instance.pk).exists():
            raise ValidationError('Вариант с таким артикулом уже существует')
        
        if len(sku) < 3:
            raise ValidationError('Артикул должен содержать минимум 3 символа')
        
        return sku
    
class ArticleForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        label='Теги',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'чай, кофе, напитки'
        }),
        help_text='Введите теги через запятую'
    )
    
    class Meta:
        model = Article
        fields = ['title', 'content', 'slugarticle']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 15}),
            'slugarticle': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            tags = self.instance.tags.all()
            self.fields['tags_input'].initial = ', '.join(tag.name for tag in tags)
    
    def clean_title(self):
        title = self.cleaned_data['title']
        if len(title) < 5:
            raise ValidationError('Заголовок должен содержать минимум 5 символов')
        return title
    
    def clean_content(self):
        content = self.cleaned_data['content']
        if len(content) < 50:
            raise ValidationError('Содержание должно содержать минимум 50 символов')
        return content
    
    def save(self, commit=True):
        article = super().save(commit=False)
        
        if commit:
            article.save()
        
        tags_input = self.cleaned_data.get('tags_input', '')
        if tags_input:
            tag_names = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
            article.tags.set(tag_names)
        else:
            article.tags.clear()
        
        return article