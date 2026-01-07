from django.urls import path
from .views import BoardCreateAPI, UpdateBoardAPI, TaskCreateAPI, GetBoardAPI, TaskEditAPI, BoardMemberAPI, VerifyAPI

urlpatterns = [
    path('create-board/', BoardCreateAPI.as_view()),
    path('update-board/<int:pk>/', UpdateBoardAPI.as_view()),
    path('create-task/', TaskCreateAPI.as_view()),
    path('get-detail-board/', GetBoardAPI.as_view()),
    path('edit-task/<int:pk>/', TaskEditAPI.as_view()),
    path('board-member/', BoardMemberAPI.as_view()),
    path('verify-email/', VerifyAPI.as_view())
]