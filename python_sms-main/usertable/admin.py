from django.contrib import admin
from .models import usertable, Query

# Register your models here.
class UsertableAdmin(admin.ModelAdmin):
	list_display=['name','email','created_at']
	list_filter=('name','email','created_at',)
	ordering=['created_at']
	list_display=['name','email','created_at']
admin.site.register(usertable,UsertableAdmin)	
class QueryAdmin(admin.ModelAdmin):
	list_display = ('title', 'user', 'status', 'created_at', 'updated_at')
	list_filter = ('status', 'created_at')
	search_fields = ('title', 'message', 'remark')
	actions = ['mark_resolved', 'mark_closed']

	def mark_resolved(self, request, queryset):
		queryset.update(status='resolved')
	mark_resolved.short_description = "Mark selected queries as resolved"

	def mark_closed(self, request, queryset):
		queryset.update(status='closed')
	mark_closed.short_description = "Mark selected queries as closed"

admin.site.register(Query, QueryAdmin)
