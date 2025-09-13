from rest_framework import serializers
from .models import Person,Color
from django.contrib.auth.models import User

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, data):
        if User.objects.filter(username=data['username']).exists():
            raise serializers.ValidationError("Username already exists")
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError("Email already exists")
        return data
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
        )
        user.set_password(validated_data['password'])
        user.save()
        print(validated_data)

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['color_name']
class PeopleSerializer(serializers.ModelSerializer):
    color = ColorSerializer(many = True)
    country = serializers.SerializerMethodField()
    class Meta:
        model = Person
        fields = '__all__'
        # depth = 1

    def get_country(self, obj):
        color_obj = Color.objects.get(id=obj.color.id)
        return {"country": "Pakistan", "color": color_obj.color_name,"hex_code":"#000"}

    def validate(self, data):
        special_characters = "!@#$%^&*()-+=,<>/"
        if any(c in special_characters for c in data['name']):
            raise serializers.ValidationError('name cannot contain special chars')

        if data.get('age') and data['age']<18:
            raise serializers.ValidationError("Age must be at least 18")
        return data