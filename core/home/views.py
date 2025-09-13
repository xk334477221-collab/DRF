
from rest_framework.decorators import api_view
from rest_framework.response import Response
from home.models import Person
from home.serializers import PeopleSerializer,LoginSerializer, RegisterSerializer
from rest_framework.views import APIView
from rest_framework import viewsets,status
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import action


class LoginAPI(APIView):
    def post(self,request):
        data = request.data
        serializer= LoginSerializer(data=data)
        if not serializer.is_valid():
            return Response({
                'status':False,
                'message':serializer.errors,
            },status.HTTP_400_BAD_REQUEST)
        data = serializer.data
        print(data)
        user = User.objects.get(email=data['email'])
        if not user.check_password(data['password']):
            return Response({
                'status':False,
                'message':'Incorrect Password'
            },status.HTTP_400_BAD_REQUEST)
        print(serializer.data)
        if not user:
            return Response({
                'status':False,
                'message':'User does not exist'
            },status.HTTP_400_BAD_REQUEST)
        token,_ = Token.objects.get_or_create(user=user)
        print(token)
        return Response({
            'status':True,
            'message':'Login Successfully',
            'token':token.key,
        },status.HTTP_200_OK) 

class RegisterAPI(APIView):
    def post(self,request):
        data = request.data
        serializer = RegisterSerializer(data=data)
        # if serializer.is_valid():

        if not serializer.is_valid():
            return Response({
                'status':False,
                'message':serializer.errors,
            },status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response({'status':True,'message':'User Created Successfully'},status.HTTP_201_CREATED)
@api_view(['GET', 'POST'])
def index(request):
    if request.method == 'GET':
        json_response = {
            'course_name': 'Python',
            'learn': ['Django', 'Flask', 'FastAPI', 'Tornado'],
            'course_provider': 'CodeWithHarry'
        }
    else:
        data=request.data
        print(data)
        json_response = {
            'course_name': 'Python',
            'learn': ['Django', 'Flask', 'FastAPI', 'Tornado'],
            'course_provider': 'CodeWithHarry'
        }

    return Response(json_response)



@api_view(['POST'])
def login(request):
    data = request.data
    serializer= LoginSerializer(data)
    if serializer.is_valid():
        data = serializer.data
        print(data)
    return Response({"message:success"})

from django.core.paginator import Paginator
class PersonAPI(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]
    def get(self,request):
        print(request.user)
        objs= Person.objects.filter(color_isnull=False)
        page = request.GET.get('page',1)
        page_size = 3
        try:    
            paginator = Paginator(objs,page_size)
        except:
            return Response({"error":"Invalid page number"},status=400)
        print(paginator.page(page))
        serializer= PeopleSerializer(paginator.page(page), many=True)
        return Response(serializer.data)

    def put(self,request):
        data = request.data
        serializer = PeopleSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
    def post(self,request):
        data = request.data
        serializer = PeopleSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
    def delete(self,request):
        data = request.data
        obj = Person.objects.get(id=data.get('id'))
        obj.delete()
        return Response({"message":"Deleted Successfully"})
    def patch(self,request):
        data = request.data
        obj = Person.objects.get(id=data.get('id'))
        serializer = PeopleSerializer(data=data,partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

@api_view(['GET','POST','PUT','PATCH','DELETE'])
def person(request):
    if request.method == 'GET':
        objs= Person.objects.filter(color_isnull=False)
        serializer= PeopleSerializer(objs, many=True)
        return Response(serializer.data)
    elif request.method == 'POST':
        data = request.data
        serializer = PeopleSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    elif request.method == 'PUT':
        data = request.data
        serializer = PeopleSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
    elif request.method == 'PATCH':
        data = request.data
        obj = Person.objects.get(id=data.get('id'))
        serializer = PeopleSerializer(data=data,partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
    else:
        data = request.data
        obj = Person.objects.get(id=data.get('id'))
        obj.delete()
        return Response({"message":"Deleted Successfully"})

# def index(request):
#     courses = {
#         'course_name': 'Python',
#         'learn': ['Django', 'Flask', 'FastAPI', 'Tornado'],
#         'course_provider': 'CodeWithHarry'
#     }

#     if request.method == 'GET':
#         print(request.GET.get('search'))
#         print("you hit a GET method")
#         return Response(courses)
#     elif request.method == 'POST':
#         data = request.data
#         print("***")
#         print(data['name'])
#         print("***")
#         print("you hit a POST method")
#         return Response(courses)
#     elif request.method == 'PUT':
#         print("you hit a PUT method")
#         return Response(courses)
#     else:
#         return Response({"error": "Method not allowed"}, status=405)


class PeopleViewSet(viewsets.ModelViewSet):
    serializer_class = PeopleSerializer
    queryset = Person.objects.all()
    http_method_names = ['get','post']
    def list(self,request):
        search = request.GET.get('search')
        query = self.request
        if search:
            queryset = queryset.filter(name_startswith=search)
        
        serializer = PeopleSerializer(self.queryset, many=True)
        return Response({'status':200 ,'data':serializer.data})
    @action(detail=True, methods=['GET'])
    def send_mail_to_person(self,pk, request):
        # Implement your email sending logic here
        obj = Person.objects.get(pk=pk)
        serializer = PeopleSerializer(obj)
        return Response({"status": 200, "message": "Email sent successfully",'data':serializer.data})