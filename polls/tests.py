import datetime

from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from .models import Question

def create_question(question_text, days):
    """
    Cria uma pergunta com o 'question_text' e publica na data
    de agora + 'days' (dias positivos vão ser no futuro e dias
    negativos vão ser no passado)
    """
    time = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(question_text=question_text, pub_date=time)

class QuestionModelTests(TestCase):
    def test_was_published_recently_with_future_question(self):
        """
        was_published_recently() deve retornar False se a data
        de publicação é no futuro.
        """
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)

    def test_was_published_recently_with_old_question(self):
        """
        was_published_recently() deve retornar False se a data
        de publicação é há mais de um dia atrás
        """
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(pub_date=time)
        self.assertIs(old_question.was_published_recently(), False)

    def test_was_published_recently_with_new_question(self):
        """
        was_published_recently() deve retornar True se a data
        de publicação é há menos de um dia atrás
        """
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        new_question = Question(pub_date=time)
        self.assertIs(new_question.was_published_recently(), True)

class QuestionIndexViewTest(TestCase):
    def test_no_questions(self):
        """
        se não tem perguntas, uma mensagem apropriada é mostrada
        """
        response = self.client.get(reverse("polls:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_past_question(self):
        """
        Perguntas com a pub_date no passado tem sua data mostrada
        na página de índice.
        """
        question = create_question('EpicGaming?!', days=-30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [question])

    def test_future_question(self):
        """
        Perguntas com a pub_date no futuro não serão mostradas.
        """
        create_question(question_text="futUUUUUUUURO", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, "No polls are available.")

    def test_future_and_past_questions(self):
        question = create_question("past", days=-30)
        create_question("future", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [question],)

    def test_two_past_questions(self):
        question1 = create_question("question1", days=-10)
        question2 = create_question("question2", days=-7)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [question2, question1],)

class QuestionDetailViewTests(TestCase):
    def test_future_question(self):
        future_question = create_question(question_text="this is a future question", days=30)
        url = reverse("polls:detail", args=(future_question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        """
        a visão detalhada de uma pergunta com a pub_date no passado
        é mostrada.
        """
        past_question = create_question("SonicPelado123?", days=-3)
        url = reverse("polls:detail", args=(past_question.id,))
        response = self.client.get(url)
        self.assertContains(response, past_question.question_text)