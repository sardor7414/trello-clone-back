from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import CreateAPIView, UpdateAPIView, ListAPIView, RetrieveDestroyAPIView, RetrieveUpdateAPIView
from rest_framework.pagination import LimitOffsetPagination
from .models import Board, Task, BoardMember
from .serializers import BoardSerializer, TaskCreateSerializer, BoardDataSerializer, BoardMemberSerializer
from rest_framework.response import Response
from django.db.models import Q
from rest_framework.views import APIView


# Create your views here.

class BoardCreateAPI(CreateAPIView, ListAPIView):
    permission_classes = (IsAuthenticated, )
    pagination_class = LimitOffsetPagination
    queryset = Board.objects.all()
    serializer_class = BoardSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        return super().get_queryset().filter(
            Q(user_id=self.request.user.id) |
            Q(board_member__user_id=self.request.user.id)
        )


class UpdateBoardAPI(UpdateAPIView, RetrieveDestroyAPIView):
    permission_classes = (IsAuthenticated, )
    pagination_class = None
    queryset = Board.objects.all()
    serializer_class = BoardSerializer


class TaskCreateAPI(CreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskCreateSerializer

    def get_serializer_context(self):
        res = super().get_serializer_context()
        res['user'] = self.request.user
        return res

class GetBoardAPI(ListAPIView):
    queryset = Board.objects.all()
    serializer_class = BoardDataSerializer
    pagination_class = None

    def get_queryset(self):
        params = self.request.query_params
        print(params)
        board_id = params.get('board_id')
        if not board_id:
            return None
        queryset = super().get_queryset().filter(id=board_id, user_id=self.request.user.id).first()
        if not queryset:
            return None
        return queryset.board_columns.all()


class TaskEditAPI(RetrieveUpdateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskCreateSerializer

class BoardMemberAPI(CreateAPIView):
    permission_classes = (IsAuthenticated, )
    serializer_class = BoardMemberSerializer

    def perform_create(self, serializer):
        return serializer.save(inviter_id=self.request.user.id)


class VerifyAPI(APIView):

    def post(self, request):
        data = request.data
        token = data.get('token')
        print(token)
        code = data.get('code')
        if not token or not code:
            return Response({"error", "Token or code not given"})
        board_member = BoardMember.objects.filter(
            is_active=False, token=token, code=code
        ).first()
        if board_member:
            board_member.is_active = True
            board_member.save()
            return Response({"status": True})
        return Response({"status": False})