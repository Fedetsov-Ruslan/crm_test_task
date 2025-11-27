from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Tuple
import random
from src.models.operator import Operator
from src.models.contact import Contact
from src.repositories.lead_repository import LeadRepository
from src.repositories.contact_repository import ContactRepository
from src.repositories.operator_source_repository import OperatorSourceRepository
from src.schemas.contact import ContactCreate


class DistributionService:
    """
    Сервис распределения обращений между операторами.

    Логика работы:
    1. Определяет или создает лида по внешнему ID
    2. Находит доступных операторов для источника
    3. Фильтрует операторов по активности и нагрузке
    4. Распределяет обращение с учетом весов операторов
    5. Создает обращение и связывает с лидом, источником и оператором

    Критерии выбора оператора:
    - Оператор должен быть активен
    - Текущая нагрузка оператора < max_active_leads
    - Выбор происходит случайным образом с вероятностью пропорциональной весу

    Нагрузка оператора = количество активных обращений (is_active=True)
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.contact_repo = ContactRepository(db)
        self.operator_source_repo = OperatorSourceRepository(db)

    async def create_contact(self, contact_data: ContactCreate) -> Tuple[Contact, Optional[str]]:
        """
        Создать обращение с автоматическим распределением оператора.

        Args:
            contact_data: Данные обращения

        Returns:
            Tuple[Contact, Optional[str]]: Созданное обращение и сообщение об ошибке (если есть)
        """
        lead = await self.lead_repo.get_or_create(
            external_id=contact_data.lead_external_id,
            name=contact_data.lead_name,
            phone=contact_data.lead_phone,
            email=contact_data.lead_email
        )

        operator, error_message = await self._select_operator_for_source(contact_data.source_id)

        contact = await self.contact_repo.create(
            lead_id=lead.id,
            source_id=contact_data.source_id,
            operator_id=operator.id if operator else None,
            message=contact_data.message
        )

        return contact, error_message

    async def _select_operator_for_source(self, source_id: int) -> Tuple[Optional[Operator], Optional[str]]:
        """
        Выбрать оператора для источника с учетом весов и нагрузки.

        Args:
            source_id: ID источника

        Returns:
            Tuple[Optional[Operator], Optional[str]]: Выбранный оператор и сообщение об ошибке
        """
        # Получить все связи операторов с данным источником
        operator_sources = await self.operator_source_repo.get_by_source(source_id)

        if not operator_sources:
            return None, f"Нет операторов, назначенных на источник {source_id}"

        available_operators = []
        for op_source in operator_sources:
            operator = op_source.operator

            if not operator.is_active:
                continue

            current_load = await self.contact_repo.get_active_contacts_count_by_operator(operator.id)
            if current_load >= operator.max_active_leads:
                continue

            available_operators.append((operator, op_source.weight))

        if not available_operators:
            return None, "Нет доступных операторов (все перегружены или неактивны)"

        selected_operator = self._weighted_random_choice(available_operators)

        return selected_operator, None

    def _weighted_random_choice(self, operators_with_weights: list) -> Operator:
        """
        Взвешенный случайный выбор оператора.

        Оператор с большим весом имеет большую вероятность быть выбранным.
        Например, если веса 10 и 30, то вероятности будут 25% и 75%.

        Args:
            operators_with_weights: Список кортежей (оператор, вес)

        Returns:
            Operator: Выбранный оператор
        """
        operators = [op for op, _ in operators_with_weights]
        weights = [weight for _, weight in operators_with_weights]

        return random.choices(operators, weights=weights, k=1)[0]

    async def get_operator_statistics(self, operator_id: int) -> dict:
        """
        Получить статистику оператора.

        Args:
            operator_id: ID оператора
  
        Returns:
            dict: Статистика оператора
        """
        active_contacts = await self.contact_repo.get_active_contacts_count_by_operator(operator_id)
        all_contacts = await self.contact_repo.get_by_operator_id(operator_id)

        return {
            "active_contacts": active_contacts,
            "total_contacts": len(all_contacts),
            "closed_contacts": len([c for c in all_contacts if not c.is_active])
        }
