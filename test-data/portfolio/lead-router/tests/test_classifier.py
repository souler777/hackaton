from app.classifier import classify, normalize, priority_of
from app.models import Department, Priority


def test_normalize_drops_punctuation_and_yo():
    assert normalize("Счёт, пожалуйста!") == "счет пожалуйста"


def test_delivery_goes_to_logistics():
    result = classify("Когда будет доставка? Машина не приехала на склад, нужен трек")
    assert result.department is Department.logistics
    assert {"доставк", "склад", "машин"} <= set(result.matched)


def test_claim_goes_to_claims():
    result = classify("Пришёл груз с повреждением, хотим оформить претензию и компенсацию")
    assert result.department is Department.claims
    assert result.confidence > 0.5


def test_price_request_goes_to_sales():
    assert classify("Пришлите коммерческое предложение и стоимость перевозки").department is Department.sales


def test_billing_with_yo_and_e():
    assert classify("Нужен акт сверки и счет на оплату").department is Department.billing
    assert classify("Нужен счёт").department is Department.billing


def test_unknown_text_falls_back_to_support_with_low_confidence():
    result = classify("Добрый день, подскажите пожалуйста")
    assert result.department is Department.support
    assert result.confidence < 0.35
    assert result.matched == []


def test_single_hit_confidence_is_damped():
    assert classify("Где доставка").confidence == 0.8


def test_priority():
    assert priority_of("Срочно! Линия простаивает") is Priority.high
    assert priority_of("Не срочно, на будущее") is Priority.low
    assert priority_of("Нужна доставка") is Priority.normal
