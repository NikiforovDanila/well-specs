"""Спецификации функций подсистемы аварийной диагностики (Вариант Б)."""
from well_design import config

def validate_telemetry(
    q_liq: float, w_pct: float, p_res: float, p_bhp: float
) -> tuple[bool, str]:
    """Проверяет вхождение всех параметров телеметрии в допустимые физические границы.
    Args:
        q_liq (float): Дебит жидкости, м³/сут.
        w_pct (float): Обводнённость, %.
        p_res (float): Пластовое давление, МПа.
        p_bhp (float): Забойное давление, МПа.
    Returns:
        tuple[bool, str]: Кортеж (Флаг_успеха, Сообщение_о_результате).
    """
    if not (config.Q_LIMITS[0] <= q_liq <= config.Q_LIMITS[1]):
        return False, "Ошибка: Qж вне диапазона"
    if not (config.W_LIMITS[0] <= w_pct <= config.W_LIMITS[1]):
        return False, "Ошибка: W вне диапазона"
    if not (config.P_RES_LIMITS[0] <= p_res <= config.P_RES_LIMITS[1]):
        return False, "Ошибка: Pпл вне диапазона"
    if not (config.P_BHP_LIMITS[0] <= p_bhp <= config.P_BHP_LIMITS[1]):
        return False, "Ошибка: Pзаб вне диапазона"
    return True, "Телеметрия в норме"

def calc_hydraulics(q_liq: float, p_res: float, p_bhp: float) -> tuple[float, float]:
    """Вычисляет депрессию на пласт (ΔP) и коэффициент продуктивности (J).
    Бизнес-правило (BR-02): ΔP = p_res - p_bhp. Если ΔP <= 0, J = 0.0.
    Args:
        q_liq (float): Дебит жидкости, м³/сут.
        p_res (float): Пластовое давление, МПа.
        p_bhp (float): Забойное давление, МПа.
    Returns:
        tuple[float, float]: Кортеж (drawdown_mpa, productivity_index).
    """
    drawdown = p_res - p_bhp
    if drawdown <= 0:
        return drawdown, 0.0
    prod_index = q_liq / drawdown
    return drawdown, prod_index

def determine_status_code(
    drawdown: float,
    w_pct: float,
    prod_index: float,
    p_bhp: float = 0.0,
    j_norm: float = config.J_NORM_DEFAULT,
) -> str:
    """Классифицирует техническое состояние скважины по приоритетной цепочке условий.
    Args:
        drawdown (float): Депрессия на пласт, МПа.
        w_pct (float): Обводнённость, %.
        prod_index (float): Коэффициент продуктивности, м³/(сут·МПа).
        p_bhp (float): Забойное давление, МПа.
        j_norm (float): Нормативный коэффициент продуктивности.
    Returns:
        str: Код технического состояния.
    """
    # Упражнение 4 (правка заказчика): если забойное давление больше 50 МПа -> авария OVERPRESSURE
    if p_bhp > 50.0:
        return "OVERPRESSURE"
    if drawdown < 0.0:
        return "BLOWOUT"
    elif drawdown <= config.DP_MIN_ACTIVE:
        return "IDLE"
    elif w_pct >= config.W_CRITICAL:
        return "WATERED"
    elif prod_index < j_norm:
        return "CLOGGED"
    else:
        return "NORMAL"

def route_dispatcher_action(status_code: str) -> tuple[str, int]:
    """Маршрутизирует код состояния в текстовую директиву диспетчеру через match-case.
    Args:
        status_code (str): Код состояния скважины.
    Returns:
        tuple[str, int]: Кортеж (Директива, Уровень критичности 0-3).
    """
    match status_code:
        case "OVERPRESSURE":
            return "Критическое забойное давление! Требуется стравливание.", 3
        case "BLOWOUT":
            return "Авария: выброс! Экстренное глушение скважины.", 3
        case "IDLE":
            return "Скважина простаивает или мала депрессия. Проверить режим.", 1
        case "WATERED":
            return "Высокая обводнённость. Подготовка к водоизоляции.", 2
        case "CLOGGED":
            return "Падение продуктивности. Запланировать соляно-кислотную обработку.", 2
        case "NORMAL":
            return "Режим штатный. Продолжить мониторинг.", 0
        case _:
            return "Неизвестный статус.", 0

if __name__ == "__main__":
    print("ПРОВЕРКА СПЕЦИФИКАЦИЙ МОДУЛЯ (Вариант Б)")
    print("-" * 50)
    sample_q = 72.0
    sample_w = 80.0
    sample_p_res = 23.5
    sample_p_bhp = 18.8
    sample_dp, sample_j = calc_hydraulics(sample_q, sample_p_res, sample_p_bhp)
    code = determine_status_code(sample_dp, sample_w, sample_j, sample_p_bhp)
    directive, level = route_dispatcher_action(code)

    print(f"Входные данные: Qж={sample_q}, W={sample_w}%, Pпл={sample_p_res}, Pзаб={sample_p_bhp}")
    print(f"Рассчитанная ΔP={sample_dp:.2f} МПа, J={sample_j:.2f} -> Код состояния: {code}")
    print(f"Директива диспетчеру: {directive} (Уровень критичности: {level})")
    print("-" * 50)
    print("Результат проверки упражнения с help():")
    help(determine_status_code)
