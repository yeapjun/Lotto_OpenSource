from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import LottoDraw, LottoTicket, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """커스텀 User 모델 - AbstractUser 기반이므로 BaseUserAdmin 상속."""
    list_display = ('username', 'email', 'user_type', 'is_staff', 'date_joined')
    list_filter = ('user_type', 'is_staff', 'is_active')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('로또 사이트 권한', {'fields': ('user_type',)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('로또 사이트 권한', {'fields': ('user_type',)}),
    )
    search_fields = ('username', 'email')
    ordering = ('-date_joined',)


@admin.register(LottoDraw)
class LottoDrawAdmin(admin.ModelAdmin):
    list_display = ('draw_number', 'numbers', 'bonus_number', 'is_drawn', 'drawn_at')
    list_filter = ('is_drawn',)
    ordering = ('-draw_number',)
    readonly_fields = ('drawn_at',)


@admin.register(LottoTicket)
class LottoTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'draw', 'numbers', 'is_auto', 'purchased_at', 'get_rank')
    list_filter = ('is_auto', 'draw__is_drawn')
    search_fields = ('user__username',)
    ordering = ('-purchased_at',)
    readonly_fields = ('purchased_at',)

    @admin.display(description='등수')
    def get_rank(self, obj):
        rank = obj.get_rank()
        return f'{rank}등' if rank else ('낙첨' if obj.draw.is_drawn else '-')
