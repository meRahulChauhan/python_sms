from django.urls import path
from . import views
app_name='user_table'
urlpatterns=[
    path('dashboard/user',views.user_view,name='view_user'),
    path('dashboard/user_delete/<str:pk>/',views.user_delete,name='user_delete'),
    # Query management
    path('query/new/', views.new_query, name='new_query'),
    path('queries/', views.query_list, name='query_list'),
    path('query/<int:pk>/', views.query_detail, name='query_detail'),
]