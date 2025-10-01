document.addEventListener('DOMContentLoaded', function () {
	// Плавное скрытие сообщений об успехе/ошибке
	const messages = document.querySelectorAll('.messages > div')
	if (messages.length) {
		setTimeout(() => {
			messages.forEach(msg => {
				msg.style.transition = 'opacity 0.5s ease'
				msg.style.opacity = '0'
				setTimeout(() => {
					msg.style.display = 'none'
				}, 500)
			})
		}, 3000)
	}

	// Подсветка активной ссылки в навигации
	const currentPath = window.location.pathname
	const navLinks = document.querySelectorAll('nav a')
	navLinks.forEach(link => {
		if (link.getAttribute('href') === currentPath) {
			link.classList.add('bg-blue-600')
		}
	})

	// Анимация при наведении на карточки опросов
	const surveyCards = document.querySelectorAll('.survey-list li, .grid > div')
	surveyCards.forEach(card => {
		card.addEventListener('mouseenter', () => {
			card.style.transform = 'translateY(-3px)'
			card.style.transition = 'transform 0.2s ease'
		})
		card.addEventListener('mouseleave', () => {
			card.style.transform = 'translateY(0)'
		})
	})

	// Улучшение UX для форм ввода
	const formInputs = document.querySelectorAll(
		'input[type="text"], input[type="password"], input[type="email"], textarea'
	)
	formInputs.forEach(input => {
		// Добавляем подсветку при фокусе
		input.addEventListener('focus', () => {
			input.parentElement.classList.add('input-focused')
		})

		input.addEventListener('blur', () => {
			input.parentElement.classList.remove('input-focused')
		})

		// Добавляем индикатор заполнения
		input.addEventListener('input', () => {
			if (input.value.length > 0) {
				input.classList.add('has-value')
			} else {
				input.classList.remove('has-value')
			}
		})
	})

	// Улучшение для опросов - подсчет выбранных ответов
	const multipleChoiceQuestions = document.querySelectorAll('fieldset')
	if (multipleChoiceQuestions.length) {
		multipleChoiceQuestions.forEach(fieldset => {
			const checkboxes = fieldset.querySelectorAll('input[type="checkbox"]')
			if (checkboxes.length) {
				const counter = document.createElement('div')
				counter.className = 'text-xs text-gray-500 mt-2'
				counter.textContent = 'Выбрано: 0 из ' + checkboxes.length
				fieldset.appendChild(counter)

				checkboxes.forEach(checkbox => {
					checkbox.addEventListener('change', () => {
						const checkedCount = fieldset.querySelectorAll(
							'input[type="checkbox"]:checked'
						).length
						counter.textContent =
							'Выбрано: ' + checkedCount + ' из ' + checkboxes.length
					})
				})
			}
		})
	}

	// Подтверждение отправки формы опроса
	const surveyForm = document.querySelector('form[action*="survey_detail"]')
	if (surveyForm) {
		surveyForm.addEventListener('submit', function (e) {
			const isConfirmed = confirm(
				'Вы уверены, что хотите отправить ответы? После отправки вы не сможете изменить их.'
			)
			if (!isConfirmed) {
				e.preventDefault()
			}
		})
	}
})
