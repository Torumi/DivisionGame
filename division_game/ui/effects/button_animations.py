from typing import TYPE_CHECKING

from PyQt6.QtCore import (
	QEasingCurve,
	QParallelAnimationGroup,
	QPropertyAnimation,
)
from PyQt6.QtWidgets import QGraphicsOpacityEffect

if TYPE_CHECKING:
	from PyQt6.QtWidgets import QPushButton


class ButtonAnimations:
	@staticmethod
	def press_scale(  # noqa: PLR0915
		button: "QPushButton",
		ratio: tuple[float, float],
		duration_msecs: int,
	) -> None:
		if not button.isEnabled():
			return

		def stop_running_animation() -> None:
			anim = getattr(button, "_anim", None)
			if anim is not None:
				anim.stop()

		def build_group(
			start_width: int,
			start_height: int,
			end_width: int,
			end_height: int,
			easing: QEasingCurve.Type,
		) -> QParallelAnimationGroup:
			min_w_anim = QPropertyAnimation(button, b"minimumWidth")
			min_w_anim.setDuration(duration_msecs)
			min_w_anim.setStartValue(start_width)
			min_w_anim.setEndValue(end_width)
			min_w_anim.setEasingCurve(easing)

			max_w_anim = QPropertyAnimation(button, b"maximumWidth")
			max_w_anim.setDuration(duration_msecs)
			max_w_anim.setStartValue(start_width)
			max_w_anim.setEndValue(end_width)
			max_w_anim.setEasingCurve(easing)

			min_h_anim = QPropertyAnimation(button, b"minimumHeight")
			min_h_anim.setDuration(duration_msecs)
			min_h_anim.setStartValue(start_height)
			min_h_anim.setEndValue(end_height)
			min_h_anim.setEasingCurve(easing)

			max_h_anim = QPropertyAnimation(button, b"maximumHeight")
			max_h_anim.setDuration(duration_msecs)
			max_h_anim.setStartValue(start_height)
			max_h_anim.setEndValue(end_height)
			max_h_anim.setEasingCurve(easing)

			group = QParallelAnimationGroup(button)
			group.addAnimation(min_w_anim)
			group.addAnimation(max_w_anim)
			group.addAnimation(min_h_anim)
			group.addAnimation(max_h_anim)

			return group

		def on_press() -> None:
			current_width = button.width()
			current_height = button.height()

			target_width = max(1, int(current_width * ratio[0]))
			target_height = max(1, int(current_height * ratio[1]))

			button._original_size = (current_width, current_height)

			stop_running_animation()

			group = build_group(
				start_width=current_width,
				start_height=current_height,
				end_width=target_width,
				end_height=target_height,
				easing=QEasingCurve.Type.OutCubic,
			)
			group.start()
			button._anim = group

		def on_release() -> None:
			current_width = button.width()
			current_height = button.height()

			original_width, original_height = getattr(
				button,
				"_original_size",
				(current_width, current_height),
			)

			stop_running_animation()

			group = build_group(
				start_width=current_width,
				start_height=current_height,
				end_width=original_width,
				end_height=original_height,
				easing=QEasingCurve.Type.OutBack,
			)
			group.start()
			button._anim = group

		button.pressed.connect(on_press)
		button.released.connect(on_release)

	@staticmethod
	def hover_opacity(
		button: "QPushButton",
		target_opacity: float,
		duration_msecs: int,
	) -> None:
		if not button.isEnabled():
			return

		effect = button.graphicsEffect()

		if not isinstance(effect, QGraphicsOpacityEffect):
			effect = QGraphicsOpacityEffect(button)
			effect.setOpacity(1.0)
			button.setGraphicsEffect(effect)

		def stop_running_animation() -> None:
			anim = getattr(button, "_opacity_anim", None)
			if anim is not None:
				anim.stop()

		def animate(to_opacity: float) -> None:
			stop_running_animation()

			anim = QPropertyAnimation(effect, b"opacity")
			anim.setDuration(duration_msecs)
			anim.setStartValue(effect.opacity())
			anim.setEndValue(to_opacity)
			anim.setEasingCurve(QEasingCurve.Type.OutCubic)

			anim.start()
			button._opacity_anim = anim

		def on_enter(_):
			if not button.isEnabled():
				return

			animate(target_opacity)

		def on_leave(_):
			animate(1.0)

		button.enterEvent = on_enter
		button.leaveEvent = on_leave
