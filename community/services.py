from django.db.models import Q

from .models import Friendship


def ordered_pair(user_a, user_b):
    """Возвращает пару (меньший ID, больший ID)."""
    if user_a.pk < user_b.pk:
        return user_a, user_b
    return user_b, user_a


def send_friend_request(from_user, to_user):
    """Создаёт заявку. Возвращает код: created, self, friends, already_sent, incoming."""
    if from_user.pk == to_user.pk:
        return "self"

    low, high = ordered_pair(from_user, to_user)

    friendship, created = Friendship.objects.get_or_create(
        user_low=low, user_high=high, defaults={"requested_by": from_user}
    )

    if created:
        return "created"
    if friendship.status == Friendship.ACCEPTED:
        return "friends"
    if friendship.requested_by_id == from_user.pk:
        return "already_sent"
    return "incoming"


def relation_state(viewer, target):
    """Определяет состояние отношений между пользователями."""
    if not viewer.is_authenticated:
        return "guest"
    if viewer.pk == target.pk:
        return "self"

    low, high = ordered_pair(viewer, target)
    friendship = Friendship.objects.filter(user_low=low, user_high=high).first()

    if friendship is None:
        return "none"
    if friendship.status == Friendship.ACCEPTED:
        return "friends"
    if friendship.requested_by_id == viewer.pk:
        return "pending_out"
    return "pending_in"


def incoming_requests(user):
    """Входящие заявки в друзья."""
    items = (
        Friendship.objects.filter(status=Friendship.PENDING)
        .filter(Q(user_low=user) | Q(user_high=user))
        .exclude(requested_by=user)
        .select_related("requested_by")
    )
    return [{"friendship": item, "user": item.requested_by} for item in items]


def outgoing_requests(user):
    """Исходящие заявки в друзья."""
    items = Friendship.objects.filter(
        status=Friendship.PENDING, requested_by=user
    ).select_related("user_low", "user_high")

    return [{"friendship": item, "user": item.other_user(user)} for item in items]
def _involving(user):
    return Q(user_low=user) | Q(user_high=user)


def accept_request(friendship_id, user):
    """Принять заявку может только получатель."""
    updated = (
        Friendship.objects.filter(pk=friendship_id, status=Friendship.PENDING)
        .filter(_involving(user))
        .exclude(requested_by=user)
        .update(status=Friendship.ACCEPTED)
    )
    return updated == 1


def decline_request(friendship_id, user):
    """Отклонить заявку может только получатель."""
    deleted, _ = (
        Friendship.objects.filter(pk=friendship_id, status=Friendship.PENDING)
        .filter(_involving(user))
        .exclude(requested_by=user)
        .delete()
    )
    return deleted == 1


def remove_friend(friendship_id, user):
    """Удалить из друзей может любая сторона."""
    deleted, _ = (
        Friendship.objects.filter(pk=friendship_id, status=Friendship.ACCEPTED)
        .filter(_involving(user))
        .delete()
    )
    return deleted == 1


def friends_of(user):
    """Список друзей пользователя."""
    items = (
        Friendship.objects.filter(status=Friendship.ACCEPTED)
        .filter(_involving(user))
        .select_related("user_low", "user_high")
    )
    return [{"friendship": item, "user": item.other_user(user)} for item in items]