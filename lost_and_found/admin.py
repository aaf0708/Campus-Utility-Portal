from django.contrib import admin
from django.contrib import messages
from .models import LostItem, FoundItem, Claim, LendItem, BorrowRequest, Event, Certificate, Ride, RideRequest
admin.site.register(LostItem)
admin.site.register(FoundItem)
admin.site.register(Claim)
admin.site.register(LendItem)
admin.site.register(BorrowRequest)
admin.site.register(Ride)
admin.site.register(RideRequest)

# -----------------------------------------------------------------------
# Existing models
# -----------------------------------------------------------------------


# -----------------------------------------------------------------------
# Certificate Admin
# -----------------------------------------------------------------------
@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = [
        'certificate_id', 'user', 'event', 'issued_at',
        'organizer_name', 'has_pdf',
    ]
    list_filter = ['event', 'issued_at']
    search_fields = ['certificate_id', 'user__username', 'event__title']
    readonly_fields = [
        'certificate_id', 'user', 'event', 'issued_at',
        'pdf_file', 'qr_code',
    ]
    ordering = ['-issued_at']

    def has_pdf(self, obj):
        return bool(obj.pdf_file)
    has_pdf.boolean = True
    has_pdf.short_description = 'PDF Ready'


# -----------------------------------------------------------------------
# Event Admin with "Generate Certificates" action
# -----------------------------------------------------------------------
def generate_certificates_for_event(modeladmin, request, queryset):
    """Admin action: generate PDF certificates for all RSVP'd attendees."""
    from .services.certificate_generator import generate_for_event

    total_created = 0
    total_skipped = 0
    all_errors = []

    for event in queryset:
        organizer = request.user.get_full_name() or request.user.username
        result = generate_for_event(event, organizer_name=organizer)
        total_created += result['created']
        total_skipped += result['skipped']
        all_errors.extend(result['errors'])

    if total_created:
        messages.success(
            request,
            f"✅ Generated {total_created} certificate(s). "
            f"{total_skipped} already existed and were skipped."
        )
    else:
        messages.warning(
            request,
            f"No new certificates generated. "
            f"{total_skipped} already existed."
        )

    if all_errors:
        messages.error(
            request,
            f"⚠️ {len(all_errors)} error(s): "
            + "; ".join(f"{e['user']}: {e['error']}" for e in all_errors[:3])
        )


generate_certificates_for_event.short_description = (
    "🎓 Generate certificates for all attendees"
)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'location', 'category', 'attendee_count']
    list_filter = ['category', 'date']
    search_fields = ['title', 'location']
    actions = [generate_certificates_for_event]

    def attendee_count(self, obj):
        return obj.attendees.count()
    attendee_count.short_description = 'Attendees'