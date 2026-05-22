""" from rest_framework import generics, permissions
from .models import LostItem, FoundItem, Claim
from .serializers import LostItemSerializer, FoundItemSerializer, ClaimSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.renderers import JSONRenderer
from .services.nlp_matcher import calculate_match_score
from .services.fraud_detector import calculate_fraud_score, get_risk_level
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Claim

class LostItemListCreateView(generics.ListCreateAPIView):
    queryset = LostItem.objects.all().order_by('-created_at')
    serializer_class = LostItemSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class FoundItemListCreateView(generics.ListCreateAPIView):
    queryset = FoundItem.objects.all().order_by('-created_at')
    serializer_class = FoundItemSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ClaimListCreateView(generics.ListCreateAPIView):
    queryset = Claim.objects.all().order_by('-created_at')
    serializer_class = ClaimSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        claim = serializer.save(claimant=self.request.user)

        found_item = claim.found_item

        fraud_score = calculate_fraud_score(claim, found_item)
        risk_level = get_risk_level(fraud_score)

        claim.fraud_score = fraud_score
        claim.risk_level = risk_level
        claim.save()
        

class MatchItemsView(APIView):
    permission_classes = [IsAuthenticated]
    renderer_classes = [JSONRenderer]

    def get(self, request):
        # Only the logged-in user's lost items
        lost_items = LostItem.objects.filter(user=request.user)

        # Compare with all found items
        found_items = FoundItem.objects.all()

        matches = []

        for lost_item in lost_items:
            for found_item in found_items:
                score = calculate_match_score(lost_item, found_item)

                if score >= 0.5:
                    matches.append({
                        "lost_item_id": lost_item.id,
                        "lost_title": lost_item.title,
                        "lost_description": lost_item.description,
                        "found_item_id": found_item.id,
                        "found_title": found_item.title,
                        "found_description": found_item.description,
                        "match_score": score,
                    })

        matches = sorted(matches, key=lambda x: x["match_score"], reverse=True)
        return Response(matches)

class OwnerClaimsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        claims = Claim.objects.filter(found_item__user=user)

        data = []
        for claim in claims:
            data.append({
                "id": claim.id,
                "claimant": claim.claimant.username,
                "proof_text": claim.proof_text,
                "hidden_answer": claim.hidden_answer,
                "fraud_score": claim.fraud_score,
                "risk_level": claim.risk_level,
                "status": claim.claim_status,
                "found_item_title": claim.found_item.title,
            })

        return Response(data) """

from datetime import date

# Django/DRF imports
from django.contrib.auth import authenticate, get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.renderers import JSONRenderer
from rest_framework.decorators import api_view, permission_classes
# JWT
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

# Models
from accounts.models import CustomUser
from .models import (
    LostItem,
    FoundItem,
    Claim,
    LendItem,
    BorrowRequest,
    Event,
    Certificate,
    Ride,
    RideRequest,
    RideReview,
)

# Serializers
from .serializers import (
    UserSerializer,
    LostItemSerializer,
    FoundItemSerializer,
    ClaimSerializer,
    LendItemSerializer,
    BorrowRequestSerializer,
    EventSerializer,
    CertificateSerializer,
    RideSerializer,
    RideRequestSerializer,
    RideReviewSerializer,
)

# Services
from .services.nlp_matcher import calculate_match_score, find_similar_items
from .services.fraud_detector import calculate_fraud_score, get_risk_level

class LostItemListCreateView(generics.ListCreateAPIView):
    queryset = LostItem.objects.all().order_by('-created_at')
    serializer_class = LostItemSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class FoundItemListCreateView(generics.ListCreateAPIView):
    queryset = FoundItem.objects.all().order_by('-created_at')
    serializer_class = FoundItemSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ClaimListCreateView(generics.ListCreateAPIView):
    queryset = Claim.objects.all().order_by('-created_at')
    serializer_class = ClaimSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        claim = serializer.save(claimant=self.request.user)

        found_item = claim.found_item
        fraud_score = calculate_fraud_score(claim, found_item)
        risk_level = get_risk_level(fraud_score)

        claim.fraud_score = fraud_score
        claim.risk_level = risk_level
        claim.save()


class MatchItemsView(APIView):
    permission_classes = [IsAuthenticated]
    renderer_classes = [JSONRenderer]

    def get(self, request):
        # for displaying matches to frontend
        lost_items = LostItem.objects.filter(user=request.user)
        found_items = FoundItem.objects.all()
        matches = []
        for lost_item in lost_items:
            for found_item in found_items:
                score = calculate_match_score(lost_item, found_item)
                if score >= 0.5:
                    matches.append({
                        "lost_item_id": lost_item.id,
                        "lost_title": lost_item.title,
                        "lost_description": lost_item.description,
                        "found_item_id": found_item.id,
                        "found_title": found_item.title,
                        "found_description": found_item.description,
                        "match_score": score,
                    })
        matches = sorted(matches, key=lambda x: x["match_score"], reverse=True)
        return Response(matches)

    def post(self, request):
        # for NLP description search (optional)
        description = request.data.get("description")
        found_items = FoundItem.objects.all()
        matches = find_similar_items(description, found_items)
        response = []
        for m in matches:
            response.append({
                "id": m["item"].id,
                "title": m["item"].title,
                "description": m["item"].description,
                "similarity": m["score"]
            })
        return Response(response)


class OwnerClaimsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        claims = Claim.objects.filter(found_item__user=user)

        data = []
        for claim in claims:
            data.append({
                "id": claim.id,
                "claimant": claim.claimant.username,
                "proof_text": claim.proof_text,
                "hidden_answer": claim.hidden_answer,
                "fraud_score": claim.fraud_score,
                "risk_level": claim.risk_level,
                "status": claim.claim_status,
                "found_item_title": claim.found_item.title,
            })

        return Response(data)

class UpdateClaimStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, claim_id):
        action = request.data.get("action")

        try:
            claim = Claim.objects.select_related("found_item").get(id=claim_id)
        except Claim.DoesNotExist:
            return Response(
                {"error": "Claim not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Only item owner can approve/reject
        if claim.found_item.user != request.user:
            return Response(
                {"error": "You are not authorized to update this claim."},
                status=status.HTTP_403_FORBIDDEN
            )

        if claim.found_item.status == "resolved":
            return Response(
                {"error": "This item has already been resolved."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if action == "approve":

            # approve selected claim
            claim.claim_status = "approved"
            claim.save()

            # mark item resolved
            claim.found_item.status = "resolved"
            claim.found_item.save()

            # reject all other claims
            Claim.objects.filter(
                found_item=claim.found_item
            ).exclude(id=claim.id).update(claim_status="rejected")

        elif action == "reject":

            claim.claim_status = "rejected"
            claim.save()

        else:
            return Response(
                {"error": "Invalid action. Use 'approve' or 'reject'."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            "message": f"Claim {action}d successfully.",
            "claim_id": claim.id,
            "claim_status": claim.claim_status,
            "found_item_status": claim.found_item.status,
        })


class MyLendItemsView(generics.ListAPIView):
    serializer_class = LendItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # filter items where owner is the current logged-in user
        return LendItem.objects.filter(owner=self.request.user)




# ---------------- BORROW LEND SYSTEM ---------------- #

class LendItemListCreateView(generics.ListCreateAPIView):
    queryset = LendItem.objects.all()
    serializer_class = LendItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

# ----------------------------
# Borrow Items
# ----------------------------
class BorrowItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        item_id = request.data.get("item")
        item = get_object_or_404(LendItem, id=item_id, is_available=True)

        if item.owner == request.user:
            return Response({"error": "You cannot borrow your own item"}, status=400)

        # Check if request already exists
        if BorrowRequest.objects.filter(item=item, requester=request.user, status="pending").exists():
            return Response({"error": "Request already sent"}, status=400)

        borrow_request = BorrowRequest.objects.create(item=item, requester=request.user)
        serializer = BorrowRequestSerializer(borrow_request)
        return Response(serializer.data)

# ----------------------------
# My Borrow Requests
# ----------------------------
class MyBorrowRequestsView(generics.ListAPIView):
    serializer_class = BorrowRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return BorrowRequest.objects.filter(requester=self.request.user)

# ----------------------------
# Owner Borrow Requests
# ----------------------------
class OwnerBorrowRequestsView(generics.ListAPIView):
    serializer_class = BorrowRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # fetch requests for items owned by current user
        return BorrowRequest.objects.filter(item__owner=self.request.user)

# ----------------------------
# Update Borrow Status (Approve/Reject)
# ----------------------------
class UpdateBorrowStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        borrow_request = get_object_or_404(BorrowRequest, id=pk)

        # Only owner can approve/reject
        if borrow_request.item.owner != request.user:
            return Response({"error": "Not authorized"}, status=403)

        status_update = request.data.get("status")
        if status_update not in ["approved", "rejected"]:
            return Response({"error": "Invalid status"}, status=400)

        borrow_request.status = status_update
        borrow_request.save()

        # Mark item as unavailable if approved
        if status_update == "approved":
            borrow_request.item.is_available = False
            borrow_request.item.save()

        serializer = BorrowRequestSerializer(borrow_request)
        return Response(serializer.data)

# ----------------------------
# Return Borrowed Item
# ----------------------------
class ReturnItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, id):
        borrow_request = get_object_or_404(BorrowRequest, id=id)

        # Only the requester can return their item
        if borrow_request.requester != request.user:
            return Response({"error": "Not authorized"}, status=403)

        borrow_request.status = "returned"
        borrow_request.return_date = date.today()
        borrow_request.item.is_available = True  # make the item available again
        borrow_request.item.save()
        borrow_request.save()

        return Response({"message": "Item returned successfully"})

# ----------------------------
# List My Borrowed Items
# ----------------------------
class MyBorrowedView(generics.ListAPIView):
    serializer_class = BorrowRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return BorrowRequest.objects.filter(requester=self.request.user)

# ----------------------------
# List Available Items
# ----------------------------
class AvailableItemsView(generics.ListAPIView):
    serializer_class = LendItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return LendItem.objects.filter(is_available=True).exclude(owner=self.request.user)


class EventListCreateView(generics.ListCreateAPIView):
    queryset = Event.objects.all().order_by("-date")
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

class EventRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_update(self, serializer):
        if self.request.user != self.get_object().creator:
            raise PermissionError("You cannot edit this event.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user != instance.creator:
            raise PermissionError("You cannot delete this event.")
        instance.delete()

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def rsvp_event(request, pk):
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return Response({"error": "Event not found"}, status=status.HTTP_404_NOT_FOUND)

    user = request.user
    if user in event.attendees.all():
        event.attendees.remove(user)
        return Response({"message": "RSVP removed"})
    else:
        event.attendees.add(user)
        return Response({"message": "RSVP successful"})

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_event(request):

    serializer = EventSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save(creator=request.user)
        return Response(serializer.data)

    return Response(serializer.errors)


@api_view(["GET"])
def get_events(request):

    events = Event.objects.all().order_by("date")
    serializer = EventSerializer(events, many=True)

    return Response(serializer.data)

class LoginView(APIView):
    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        user = authenticate(username=username, password=password)

        if user:
            refresh = RefreshToken.for_user(user)
            user_data = UserSerializer(user).data
            return Response({
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": user_data
            })
        else:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

class CustomTokenObtainPairView(TokenObtainPairView):

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)

        token_data = response.data
        user = self.user  # user authenticated

        return Response({
            "access": token_data["access"],
            "refresh": token_data["refresh"],
            "user": {
                "id": user.id,
                "username": user.username
            }
        })


# ============================================================
# CERTIFICATE VIEWS
# ============================================================

class MyCertificatesView(generics.ListAPIView):
    """Return all certificates belonging to the logged-in user."""
    serializer_class = CertificateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Certificate.objects.filter(
            user=self.request.user
        ).select_related('event').order_by('-issued_at')


class VerifyCertificateView(APIView):
    """Public endpoint — anyone can verify a certificate ID."""
    permission_classes = [permissions.AllowAny]

    def get(self, request, cert_id):
        try:
            cert = Certificate.objects.select_related('user', 'event').get(
                certificate_id=cert_id
            )
        except Certificate.DoesNotExist:
            return Response(
                {"valid": False, "error": "Certificate not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response({
            "valid": True,
            "certificate_id": cert.certificate_id,
            "holder_name": (
                cert.user.get_full_name()
                or getattr(cert.user, 'full_name', '')
                or cert.user.username
            ),
            "event_title": cert.event.title,
            "event_date": cert.event.date.strftime("%B %d, %Y"),
            "event_location": cert.event.location,
            "issued_at": cert.issued_at.strftime("%B %d, %Y"),
            "organizer_name": cert.organizer_name,
            "qr_code": request.build_absolute_uri(cert.qr_code.url) if cert.qr_code else None,
        })


class GenerateCertificatesView(APIView):
    """
    Admin-only: generate PDF certificates for all attendees of an event.
    POST body: { "event_id": <int>, "organizer_name": "<str optional>" }
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if not request.user.is_staff:
            return Response(
                {"error": "Admin access required."},
                status=status.HTTP_403_FORBIDDEN
            )

        event_id = request.data.get("event_id")
        organizer_name = request.data.get("organizer_name", "")
        authority_name = request.data.get("authority_name", "")
        authority_signature = request.FILES.get("authority_signature")
        base_url = request.data.get("base_url", "http://localhost:5173")

        if not event_id:
            return Response(
                {"error": "event_id is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            event = Event.objects.get(id=event_id)
        except Event.DoesNotExist:
            return Response(
                {"error": "Event not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        from .services.certificate_generator import generate_for_event
        result = generate_for_event(
            event,
            organizer_name=organizer_name or request.user.get_full_name() or "Campus Connect",
            authority_name=authority_name,
            authority_signature_file=authority_signature,
            base_url=base_url
        )

        return Response({
            "message": f"Certificates generated for event: {event.title}",
            "created": result["created"],
            "skipped": result["skipped"],
            "errors": result["errors"],
        })


class DownloadCertificateView(APIView):
    """Serve the PDF file — only the certificate owner can download."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, cert_id):
        try:
            cert = Certificate.objects.get(certificate_id=cert_id)
        except Certificate.DoesNotExist:
            return Response(
                {"error": "Certificate not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if cert.user != request.user and not request.user.is_staff:
            return Response(
                {"error": "You are not authorized to download this certificate."},
                status=status.HTTP_403_FORBIDDEN
            )

        if not cert.pdf_file:
            return Response(
                {"error": "PDF not yet generated."},
                status=status.HTTP_404_NOT_FOUND
            )

        import os
        from django.http import FileResponse
        pdf_path = cert.pdf_file.path
        if not os.path.exists(pdf_path):
            return Response(
                {"error": "PDF file missing on disk."},
                status=status.HTTP_404_NOT_FOUND
            )

        response = FileResponse(
            open(pdf_path, 'rb'),
            content_type='application/pdf'
        )
        response['Content-Disposition'] = (
            f'attachment; filename="{cert.certificate_id}.pdf"'
        )
        return response


class GenerateCertificatesFromExcelView(APIView):
    """
    Admin-only: generate certificates from an uploaded Excel file.
    Expects: event_id, excel_file (multipart).
    The Excel file should have a column 'identifier' (username or email).
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if not request.user.is_staff and getattr(request.user, 'role', '') != 'admin':
            return Response({"error": "Admin access required."}, status=status.HTTP_403_FORBIDDEN)

        event_id = request.data.get("event_id")
        excel_file = request.FILES.get("excel_file")
        authority_name = request.data.get("authority_name", "")
        authority_signature = request.FILES.get("authority_signature")
        base_url = request.data.get("base_url", "http://localhost:5173")

        if not event_id or not excel_file:
            return Response({"error": "event_id and excel_file are required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            event = Event.objects.get(id=event_id)
        except Event.DoesNotExist:
            return Response({"error": "Event not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            import pandas as pd
            df = pd.read_excel(excel_file)
            
            # Look for 'identifier', 'username', or 'email' columns
            col = None
            for c in ['identifier', 'username', 'email', 'User', 'Email', 'ID']:
                if c in df.columns:
                    col = c
                    break
            
            if not col:
                # If no known column, use the first column
                col = df.columns[0]

            identifiers = df[col].dropna().astype(str).tolist()
            
            from .services.certificate_generator import generate_for_users
            result = generate_for_users(
                event, 
                identifiers, 
                organizer_name=request.user.get_full_name() or "Campus Connect",
                authority_name=authority_name,
                authority_signature_file=authority_signature,
                base_url=base_url
            )

            return Response({
                "message": f"Bulk generation complete for {event.title}",
                "created": result["created"],
                "skipped": result["skipped"],
                "not_found": result["not_found"],
                "errors": result["errors"],
            })

        except Exception as e:
            return Response({"error": f"Failed to process Excel: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)


# =============================
# RIDE SHARING SYSTEM
# =============================

from django.utils import timezone
from datetime import timedelta

class RideListCreateView(generics.ListCreateAPIView):
    """
    List all rides or create a new one.
    Includes 'nearby' logic and 'match score' calculation in listing.
    """
    serializer_class = RideSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # We'll avoid auto-updating status in get_queryset to prevent side-effects
        # and ensure rides stay visible during testing.
        queryset = Ride.objects.filter(status__in=['open', 'full']).order_by('departure_time')
        
        pickup = self.request.query_params.get('pickup', '').strip()
        drop = self.request.query_params.get('drop', '').strip()
        
        if pickup:
            queryset = queryset.filter(pickup_location__icontains=pickup)
        if drop:
            queryset = queryset.filter(drop_location__icontains=drop)
            
        return queryset

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        
        # Inject Match Score logic
        user_pickup = request.query_params.get('my_pickup', '').strip().lower()
        user_drop = request.query_params.get('my_drop', '').strip().lower()
        user_time_str = request.query_params.get('my_time')
        
        has_search = bool(user_pickup or user_drop or user_time_str)
        
        for ride_data in response.data:
            score = 0
            # 1. Location Matching (40% each)
            ride_pickup = ride_data['pickup_location'].lower()
            ride_drop = ride_data['drop_location'].lower()
            
            if user_pickup:
                if user_pickup in ride_pickup or ride_pickup in user_pickup:
                    score += 40
            if user_drop:
                if user_drop in ride_drop or ride_drop in user_drop:
                    score += 40
            
            # 2. Time Matching (20%)
            if user_time_str:
                try:
                    # Parse times consistently
                    user_time = timezone.datetime.fromisoformat(user_time_str.replace('Z', '+00:00'))
                    ride_time = timezone.datetime.fromisoformat(ride_data['departure_time'].replace('Z', '+00:00'))
                    diff = abs((user_time - ride_time).total_seconds()) / 3600 # hours
                    if diff <= 1:
                        score += 20
                    elif diff <= 2:
                        score += 10
                except Exception:
                    pass
            
            ride_data['match_score'] = score
            
        # Sort by match score if searching, otherwise keep chronological
        if has_search:
            response.data = sorted(response.data, key=lambda x: x.get('match_score', 0), reverse=True)
            
        return response

    def perform_create(self, serializer):
        # Duplicate Prevention
        pickup = self.request.data.get('pickup_location')
        drop = self.request.data.get('drop_location')
        time = self.request.data.get('departure_time')
        
        # Check if a ride with same user, pickup, drop and time already exists
        if Ride.objects.filter(
            driver=self.request.user,
            pickup_location__iexact=pickup,
            drop_location__iexact=drop,
            departure_time=time,
            status__in=['open', 'full']
        ).exists():
            from rest_framework import serializers
            raise serializers.ValidationError({"error": "You have already posted a ride for this route and time."})

        serializer.save(driver=self.request.user)


class RideRequestView(APIView):
    """Passenger requests to join a ride."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        ride = get_object_or_404(Ride, pk=pk)
        seats = int(request.data.get('seats', 1))
        
        if ride.driver == request.user:
            return Response({"error": "You cannot join your own ride."}, status=status.HTTP_400_BAD_REQUEST)
            
        if ride.seats_available < seats:
            return Response({"error": "Not enough seats available."}, status=status.HTTP_400_BAD_REQUEST)

        if RideRequest.objects.filter(ride=ride, passenger=request.user, status='pending').exists():
            return Response({"error": "You already have a pending request for this ride."}, status=status.HTTP_400_BAD_REQUEST)

        RideRequest.objects.create(
            ride=ride,
            passenger=request.user,
            seats_requested=seats
        )
        return Response({"message": "Join request sent to driver."})


class RideActionView(APIView):
    """Driver approves or rejects a request."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        ride_request = get_object_or_404(RideRequest, pk=pk)
        action = request.data.get('action') # 'approve' or 'reject'
        
        if ride_request.ride.driver != request.user:
            return Response({"error": "Only the driver can manage requests."}, status=status.HTTP_403_FORBIDDEN)
            
        if action == 'approve':
            if ride_request.ride.seats_available < ride_request.seats_requested:
                return Response({"error": "Not enough seats left to approve this request."}, status=status.HTTP_400_BAD_REQUEST)
                
            ride_request.status = 'approved'
            ride_request.ride.seats_available -= ride_request.seats_requested
            if ride_request.ride.seats_available == 0:
                ride_request.ride.status = 'full'
            ride_request.ride.save()
            ride_request.save()
            return Response({"message": "Request approved."})
            
        elif action == 'reject':
            ride_request.status = 'rejected'
            ride_request.save()
            return Response({"message": "Request rejected."})
            
        return Response({"error": "Invalid action."}, status=status.HTTP_400_BAD_REQUEST)


class CancelRideRequestView(APIView):
    """Passenger cancels their own request."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        ride_request = get_object_or_404(RideRequest, pk=pk)
        
        if ride_request.passenger != request.user:
            return Response({"error": "You can only cancel your own requests."}, status=status.HTTP_403_FORBIDDEN)
            
        if ride_request.status == 'cancelled':
            return Response({"error": "Request already cancelled."}, status=status.HTTP_400_BAD_REQUEST)

        # If it was approved, restore the seats
        if ride_request.status == 'approved':
            ride_request.ride.seats_available += ride_request.seats_requested
            if ride_request.ride.status == 'full':
                ride_request.ride.status = 'open'
            ride_request.ride.save()

        ride_request.status = 'cancelled'
        ride_request.save()
        return Response({"message": "Request cancelled successfully."})


class MyRidesView(APIView):
    """Rides created or joined by the user."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        driving = Ride.objects.filter(driver=request.user).order_by('-departure_time')
        joining = RideRequest.objects.filter(passenger=request.user).order_by('-created_at')
        
        return Response({
            "driving": RideSerializer(driving, many=True).data,
            "joining": RideRequestSerializer(joining, many=True).data
        })


class RideDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Ride.objects.all()
    serializer_class = RideSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_destroy(self, instance):
        if instance.driver == self.request.user:
            # If driver cancels, mark as cancelled
            instance.status = 'cancelled'
            instance.save()
            # Cancel all approved requests too? Usually yes.
            instance.requests.filter(status='approved').update(status='cancelled')
        else:
            super().perform_destroy(instance)

class PostReviewView(APIView):
    """Passenger posts a review for a completed ride."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        ride = get_object_or_404(Ride, pk=pk)
        rating = int(request.data.get('rating', 5))
        comment = request.data.get('comment', '')

        # Check if user was an approved passenger
        is_approved = RideRequest.objects.filter(ride=ride, passenger=request.user, status='approved').exists()
        if not is_approved:
            return Response({"error": "Only approved passengers can review this ride."}, status=status.HTTP_403_FORBIDDEN)

        # Check if already reviewed
        if RideReview.objects.filter(ride=ride, passenger=request.user).exists():
            return Response({"error": "You have already reviewed this ride."}, status=status.HTTP_400_BAD_REQUEST)

        RideReview.objects.create(
            ride=ride,
            passenger=request.user,
            driver=ride.driver,
            rating=rating,
            comment=comment
        )
        return Response({"message": "Review submitted successfully."})

