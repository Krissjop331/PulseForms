from django.urls import path
from . import views

urlpatterns = [
    path('', views.survey_list, name='survey_list'),
    path('<int:survey_id>/', views.survey_detail, name='survey_detail'),
    path('<int:survey_id>/results/', views.survey_result, name='survey_result'),path('response/<int:response_id>/detail/', views.response_detail, name='response_detail'),
]