
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from bitetime.models import Order
from bitetime.components.order import OrderComponent


class Command(BaseCommand):
    help = "Calculate kitchen capacity and detect kitchen overload."

    IN_PREP_LIMIT = 5
    QUEUED_LIMIT = 7
    QUEUE_WAIT_LIMIT = 20
    BOTTLENECK_DELAY_LIMIT = 15

    def handle(self, *args, **options):
        now = timezone.now()

        # Get active orders
        active_orders = Order.objects.filter(
            status__in=[
                Order.Status.IN_PREP,
                Order.Status.QUEUED,
            ]
        ).prefetch_related('items__menu_item')

        # Separate orders by status
        in_prep_orders = active_orders.filter(
            status=Order.Status.IN_PREP
        )

        queued_orders = active_orders.filter(
            status=Order.Status.QUEUED
        )

        ready_orders = Order.objects.filter(
            status=Order.Status.READY,
            ready_at__isnull=False
        )

        # Calculate order counts
        in_prep_count = in_prep_orders.count()
        queued_count = queued_orders.count()
        active_count = in_prep_count + queued_count

        # Calculate workload for each chef
        chef_workloads = {}

        for order in in_prep_orders.select_related('assigned_chef'):
            chef = order.assigned_chef

            if chef and chef not in chef_workloads:
                chef_workloads[chef] = (
                    OrderComponent.get_chef_backlog(chef)
                )

        # Calculate queue waiting time
        queue_waiting_times = [
            (now - order.placed_at).total_seconds() / 60
            for order in queued_orders
        ]

        average_queue_wait = (
            sum(queue_waiting_times) / len(queue_waiting_times)
            if queue_waiting_times
            else 0
        )

        oldest_queue_wait = max(queue_waiting_times, default=0)

        # Calculate pending workload
        pending_workload = sum(
            max(
                (
                    item.menu_item.estimated_prep_minutes
                    for item in order.items.all()
                ),
                default=0
            )
            for order in queued_orders
        )

        # Check kitchen overload
        is_overloaded = (
            in_prep_count >= self.IN_PREP_LIMIT
            or queued_count >= self.QUEUED_LIMIT
            or oldest_queue_wait > self.QUEUE_WAIT_LIMIT
        )

        # Calculate waiter waiting time
        waiter_waiting_times = [
            (now - order.ready_at).total_seconds() / 60
            for order in ready_orders
        ]

        average_waiter_wait = (
            sum(waiter_waiting_times) / len(waiter_waiting_times)
            if waiter_waiting_times
            else 0
        )

        oldest_waiter_wait = max(
            waiter_waiting_times,
            default=0
        )

        # Get orders served during the last hour
        one_hour_ago = now - timedelta(hours=1)

        served_orders = Order.objects.filter(
            status=Order.Status.SERVED,
            completed_at__gte=one_hour_ago,
            completed_at__lte=now,
            ready_at__isnull=False,
            estimated_ready_at__isnull=False
        )

        # Calculate delays for served orders
        kitchen_delays = []
        serving_delays = []
        total_delays = []

        for order in served_orders:
            kitchen_delay = max(
                (
                    order.ready_at - order.estimated_ready_at
                ).total_seconds() / 60,
                0
            )

            serving_delay = max(
                (
                    order.completed_at - order.ready_at
                ).total_seconds() / 60,
                0
            )

            total_delay = max(
                (
                    order.completed_at - order.estimated_ready_at
                ).total_seconds() / 60,
                0
            )

            kitchen_delays.append(kitchen_delay)
            serving_delays.append(serving_delay)
            total_delays.append(total_delay)

        # Calculate average delays
        average_kitchen_delay = (
            sum(kitchen_delays) / len(kitchen_delays)
            if kitchen_delays
            else 0
        )

        average_serving_delay = (
            sum(serving_delays) / len(serving_delays)
            if serving_delays
            else 0
        )

        average_total_delay = (
            sum(total_delays) / len(total_delays)
            if total_delays
            else 0
        )

        # Identify likely bottleneck
        if total_delays:
            if (
                average_serving_delay <= self.BOTTLENECK_DELAY_LIMIT
                and average_kitchen_delay <= self.BOTTLENECK_DELAY_LIMIT
            ):
                bottleneck = "NONE (delays are within acceptable limits)"

            elif average_serving_delay > average_kitchen_delay:
                bottleneck = (
                    "WAITERS (orders wait too long after being ready)"
                )
            elif average_serving_delay == average_kitchen_delay:
                bottleneck = "BOTH (similar kitchen and serving delays)"

            else:
                bottleneck = (
                    "KITCHEN (orders are ready later than estimated)"
                )
        else:
            bottleneck = "N/A (no served orders in the last hour)"

        # Display report
        self.stdout.write("\n--- Kitchen Capacity Report ---")
        self.stdout.write(f"Orders in preparation: {in_prep_count}")
        self.stdout.write(f"Orders in queue: {queued_count}")
        self.stdout.write(f"Total active orders: {active_count}")

        # Display chef workloads
        self.stdout.write("\n--- Chef Workloads ---")

        for chef, workload in chef_workloads.items():
            self.stdout.write(
                f"{chef.username}: {workload:.2f} minutes remaining"
            )

        # Display queue metrics
        self.stdout.write("\n--- Queue Metrics ---")
        self.stdout.write(
            f"Average queue waiting time: {average_queue_wait:.2f} minutes"
        )
        self.stdout.write(
            f"Oldest queue waiting time: {oldest_queue_wait:.2f} minutes"
        )
        self.stdout.write(
            f"Pending workload: {pending_workload} minutes"
        )

        # Display waiter waiting metrics
        self.stdout.write("\n--- Waiter Waiting Metrics ---")
        self.stdout.write(
            f"Average waiter waiting time: {average_waiter_wait:.2f} minutes"
        )
        self.stdout.write(
            f"Oldest waiter waiting time: {oldest_waiter_wait:.2f} minutes"
        )

        # Display delay metrics
        self.stdout.write("\n--- Delay Metrics (Last Hour) ---")
        self.stdout.write(
            f"Average kitchen delay: {average_kitchen_delay:.2f} minutes"
        )
        self.stdout.write(
            f"Average serving delay: {average_serving_delay:.2f} minutes"
        )
        self.stdout.write(
            f"Average total delay: {average_total_delay:.2f} minutes"
        )

        # Display bottleneck
        self.stdout.write("\n--- Bottleneck Analysis ---")

        self.stdout.write(
            self.style.WARNING(
                f"Likely bottleneck source: {bottleneck}"
            )
        )

        # Display kitchen capacity status
        self.stdout.write("\n--- Kitchen Capacity Status ---")

        if is_overloaded:
            self.stdout.write(
                self.style.ERROR("WARNING: KITCHEN OVERLOADED!")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("Kitchen capacity is NORMAL.")
            )
