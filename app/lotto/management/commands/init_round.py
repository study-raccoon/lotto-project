import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from lotto.models import LottoDraw

User = get_user_model()


class Command(BaseCommand):
    help = "초기 회차 생성 및 관리자 계정 설정"

    def handle(self, *args, **kwargs):
        # 1회차가 없으면 생성
        if not LottoDraw.objects.exists():
            LottoDraw.objects.create(round_number=1)
            self.stdout.write(self.style.SUCCESS("제1회 생성 완료"))
        else:
            self.stdout.write("회차 이미 존재함 — 스킵")

        # 관리자 계정 생성 (없을 때만)
        admin_username = os.environ.get("ADMIN_USERNAME", "admin")
        admin_password = os.environ.get("ADMIN_PASSWORD", "admin1234")

        if not User.objects.filter(username=admin_username).exists():
            User.objects.create_superuser(
                username=admin_username,
                email="admin@lotto.local",
                password=admin_password,
            )
            self.stdout.write(self.style.SUCCESS(f"관리자 계정 생성: {admin_username}"))
        else:
            self.stdout.write(f"관리자 계정 이미 존재: {admin_username}")
