
from common.services.email import EmailService


class OrderNotificationService:

    @staticmethod
    def send_preparation_email(order):

        customer = order.customer

        if not customer.email:
            return

        EmailService.send_email(
            subject=f"Order #{order.id} is being prepared",
            message=(
                f"Hello {customer.username},\n\n"
                f"Your order #{order.id} is now being prepared.\n"
                "We will notify you when it is ready."
            ),
            recipient=customer.email
        )
