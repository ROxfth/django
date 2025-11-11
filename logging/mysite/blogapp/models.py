from django.db import models
# from django.utils.translation import gettext_lazy as _


class Author(models.Model):
    """
    Модель, представляющая автора статьи.

    Атрибуты:
        name (str): Имя автора, не более 100 символов.
        bio (str): Биография автора, произвольный текст.
    """
    name = models.CharField(max_length=100)
    bio = models.TextField()

    def __str__(self):
        """
        Возвращает строковое представление автора.

        Returns:
            str: Имя автора.
        """
        return self.name


class Category(models.Model):
    """
    Модель, представляющая категорию статьи.

    Атрибуты:
        name (str): Название категории, не более 40 символов.
    """
    name = models.CharField(max_length=40)

    def __str__(self):
        """
        Возвращает строковое представление категории.

        Returns:
            str: Название категории.
        """
        return self.name


class Tag(models.Model):
    """
    Модель, представляющая тэг статьи.

    Атрибуты:
        name (str): Название тэга, не более 20 символов.
    """
    name: str = models.CharField(max_length=20)

    def __str__(self) -> str:
        """
        Возвращает строковое представление тэга.

        Returns:
            str: Название тэга.
        """
        return self.name


class Article(models.Model):
    """
    Модель, представляющая статью в блоге.

    Атрибуты:
        title (str): Заголовок статьи, не более 200 символов.
        content (str): Основной текст статьи.
        pub_date (datetime): Дата и время публикации статьи.
        author (Author): Автор статьи (внешний ключ к модели Author).
        category (Category): Категория статьи (внешний ключ к модели Category).
        tags (ManyToManyField): Тэги, связанные со статьёй.
    """
    title: str = models.CharField(max_length=200)
    content: str = models.TextField()
    pub_date = models.DateTimeField()
    author: Author = models.ForeignKey(Author, on_delete=models.CASCADE)
    category: Category = models.ForeignKey(Category, on_delete=models.CASCADE)
    tags = models.ManyToManyField(Tag)

    def __str__(self) -> str:
        """
        Возвращает строковое представление статьи.

        Returns:
            str: Заголовок статьи.
        """
        return self.title
