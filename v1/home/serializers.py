import uuid

from rest_framework import serializers

from services import send_message_to_email
from .models import Board, Column, Task, BoardMember
from django.db import transaction
from v1.user.models import User
from v1.user.serializers import UserSerializer
import random



class BoardSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    columns = serializers.ListField(write_only=True)
    board_members = serializers.SerializerMethodField()

    class Meta:
        model = Board
        fields = ('id', 'title', 'user', 'columns', 'board_members')

    def get_user(self, instance):
        return {
            'id': instance.user.id,
            'first_name': instance.user.first_name,
            'last_name': instance.user.last_name,
            'phone': instance.user.phone
        }

    def get_board_members(self, instance):
        members = User.objects.filter(
            board_member__board_id=instance.id
        )
        serializer = UserSerializer(members, many=True)
        return serializer.data


    def create(self, validated_data):
        columns = validated_data.pop('columns')
        board = super().create(validated_data)
        with transaction.atomic():
            for column in columns:
                Column.objects.create(title=column, board=board)
        return board

    def to_representation(self, instance):
        res = super().to_representation(instance)
        columns = Column.objects.filter(board_id=instance.id)
        res['columns'] = ColumnSerializer(columns, many=True).data
        return res


class ColumnSerializer(serializers.ModelSerializer):
    class Meta:
        model = Column
        fields = ('id', 'title')

class TaskCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ('id', 'title', 'description', 'column')

    def validate(self, attrs):
        res = super().validate(attrs)
        column = res['column']
        user = self.context['request'].user
        if column.board.user.id != user.id:
            raise serializers.ValidationError("Column id not found!")
        return res


class TaskGetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ("id", "title", "description")

class BoardDataSerializer(serializers.Serializer):
    column = serializers.SerializerMethodField()
    tasks = serializers.SerializerMethodField()

    def get_column(self, instance):
        return {
            'id': instance.id,
            'title': instance.title
        }

    def get_tasks(self, instance):
        return TaskGetSerializer(instance.column_task.all(), many=True).data


class BoardMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = BoardMember
        fields = ('id', 'user', 'board')

    def validate(self, attrs):
        res = super().validate(attrs)
        board = res['board']
        user = self.context['request'].user
        board_member = BoardMember.objects.filter(board_id=board.id, user_id=user.id).first()
        if board.user.id == user.id or board_member:
            return res
        raise serializers.ValidationError("Board not found")

    def create(self, validated_data):
        with transaction.atomic():
            code = random.randint(1111, 9999)
            token = uuid.uuid4()
            data = {
                'code': code,
                'token': token
            }
            obj = self.Meta.model.objects.create(**validated_data, **data)
        send_message_to_email(obj.user.email, obj.inviter.email, code, token)
        return obj

    def to_representation(self, instance):
        res = {
            'status': True,
            'message': 'Biz sizga email orqali kod yubordik'
        }
        return res


