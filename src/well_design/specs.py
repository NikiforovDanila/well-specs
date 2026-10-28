"""Спецификации функций подсистемы аварийной диагностики (Вариант Б)."""
from well_design import config

def validate_telemetry(
    q_liq: float, w_pct: float, p_res: float, p_bhp: float
) -> tuple[bool, str]:
    """Проверяет вхождение всех параметров телеметрии в допустимые физические границы."""
    if not (config.Q_LIMITS[0] <= q_liq <= config.Q_LIMITS[1]):
        return False, "Ошибка: Qж вне диапазона"
    if not (config.W_LIMITS[0] <= w_pct <= config.W_LIMITS[1]):
        return False, "Ошибка: W вне диапазона"
    if not (config.P_RES_LIMITS[0] <= p_res <= config.P_RES_LIMITS[1]):
        return False, "Ошибка: Pпл вне д        return False, "Ошибка: Pпл вне д        return False, "Ошибка: Pпл вне д        return False, "Ошибка: Pпл вне д        reteturn True, "Телеметрия в норме"

def calc_hydraulics(q_liq: float, p_res: float, p_bhp: float) -> tuple[float, float]:
    """Вычисляет депрессию на пласт (ΔP) и коэффициент продуктивности (J).
    Бизнес-правило (BR-02): ΔP = p_res - p_bhp. Если ΔP <= 0, J = 0.0.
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
    """Классифицирует техническое состояние скважины по приоритетной цепочке условий."""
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
    """Маршрутизирует код состояния в текстовую директиву диспетчеру через match-case."""
    match status_code:
        case "OVERPRESSURE":
            return "Критическое забойное давл�            return "Кри� стравливание.            return "Критическое забойное давл�            return "Кри� стравливание.            return "Критиче:
            return "Скважина простаивает или мала депрессия. Проверить режим.", 1
        case "WATERED":
            return "Высокая обводнённость. Подготовка к водоизоляции.", 2
        case "CLOGGED":
            return "Падение продуктивности. Запланироват�            return "Пад�ную обработку.", 2
        case "NORMAL":
            return "Режим штатный. Продолжить мониторинг.", 0
        case _:
            return "Неизвестный статус.", 0

if __name__ == "__main__":
    print("ПРОВЕРКА СПЕЦИФИКАЦИЙ МОДУЛЯ (Вариант Б)")
    print("-" * 50)
    sample_dp, sample_w, sample_j, sample_bhp = 8.0, 35.0, 6.5, 20.0
    code = determine_status_code(sample_dp, sample_w, sample_j, sample_bhp)
    directive, level = route_dispatcher_action(code)
    print(f"Входные тестовые данные: ΔP={sample_dp}, W={sample_w}%, J={sample_j}, Pзаб={sample_bhp}")
    print(f"Полученный код состояния: {code}")
    print(f"Директива диспетчеру: {directive} (Уровень критичности: {level})")
    print("-" * 50)
    print("Результат проверки упражнения с help():")
    help(determine_status_code)
