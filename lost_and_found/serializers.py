from rest_framework import serializers
from .models import LostItem, FoundItem, Claim
from .models import LendItem, BorrowRequest
from accounts.models import CustomUser
from .models import Event, Certificate

from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class LostItemSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = LostItem
        fields = '__all__'
        read_only_fields = ['user']


class FoundItemSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = FoundItem
        fields = '__all__'
        read_only_fields = ['user']


class ClaimSerializer(serializers.ModelSerializer):
    claimant = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Claim
        fields = '__all__'
        read_only_fields = ['claimant']


class UserSerializer(serializers.ModelSerializer):
    avg_rating = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = ["id", "username", "full_name", "department", "year", "avg_rating"]

    def get_avg_rating(self, obj):
        from .models import RideReview
        from django.db.models import Avg
        avg = RideReview.objects.filter(driver=obj).aggregate(Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0.0

class LendItemSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)

    class Meta:
        model = LendItem
        fields = "__all__"

class BorrowRequestSerializer(serializers.ModelSerializer):
    item = LendItemSerializer(read_only=True)
    requester = UserSerializer(read_only=True)

    class Meta:
        model = BorrowRequest
        fields = ["id", "item", "requester", "status", "requested_at"]



class EventSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    attendees = UserSerializer(read_only=True, many=True)

    class Meta:
        model = Event
        fields = '__all__'


class EventBriefSerializer(serializers.ModelSerializer):
    """Lightweight event serializer used inside CertificateSerializer."""
    class Meta:
        model = Event
        fields = ['id', 'title', 'date', 'location', 'category']


class CertificateSerializer(serializers.ModelSerializer):
    event = EventBriefSerializer(read_only=True)
    user_full_name = serializers.SerializerMethodField()

    class Meta:
        model = Certificate
        fields = [
            'id',
            'certificate_id',
            'user_full_name',
            'event',
            'issued_at',
            'organizer_name',
            'authority_name',
            'authority_signature',
            'pdf_file',
            'qr_code',
        ]

    def get_user_full_name(self, obj):
        return (
            obj.user.get_full_name()
            or obj.user.full_name
            or obj.user.username
        )

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        request = self.context.get('request')
        if request:
            if instance.qr_code:
                ret['qr_code'] = request.build_absolute_uri(instance.qr_code.url)
            if instance.pdf_file:
                ret['pdf_file'] = request.build_absolute_uri(instance.pdf_file.url)
            if instance.authority_signature:
                ret['authority_signature'] = request.build_absolute_uri(instance.authority_signature.url)
        return ret


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = {
            "id": self.user.id,
            "full_name": self.user.full_name
        }
        return data

class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer


from .models import Ride, RideRequest, RideReview

class RideReviewSerializer(serializers.ModelSerializer):
    passenger = UserSerializer(read_only=True)
    
    class Meta:
        model = RideReview
        fields = '__all__'

class RideRequestSerializer(serializers.ModelSerializer):
    passenger = UserSerializer(read_only=True)
    
    class Meta:
        model = RideRequest
        fields = '__all__'


class RideSerializer(serializers.ModelSerializer):
    driver = UserSerializer(read_only=True)
    requests = RideRequestSerializer(many=True, read_only=True)
    review = RideReviewSerializer(read_only=True)
    
    class Meta:
        model = Ride
        fields = '__all__'