import pygame
import cv2
import numpy as np

pygame.init()
screen = pygame.display.set_mode((800, 600))
image_cv2 = cv2.imread('lenin.png')
image_cv2 = cv2.cvtColor(image_cv2, cv2.COLOR_BGR2RGB)
original_image = image_cv2.copy()
current_brightness = 0
current_contrast = 1.0


def apply_corrections(image, brightness, contrast):
    img_float = image.astype(np.float32)
    img_float = 128 + (img_float - 128) * contrast
    img_float = img_float + brightness
    img_float = np.clip(img_float, 0, 255)
    return img_float.astype(np.uint8)


def apply_sepia(image):
    img_float = image.astype(np.float32)

    sepia_r = 0.393 * img_float[:, :, 0] + 0.769 * img_float[:, :, 1] + 0.189 * img_float[:, :, 2]
    sepia_g = 0.349 * img_float[:, :, 0] + 0.686 * img_float[:, :, 1] + 0.168 * img_float[:, :, 2]
    sepia_b = 0.272 * img_float[:, :, 0] + 0.534 * img_float[:, :, 1] + 0.131 * img_float[:, :, 2]

    result = np.stack([sepia_r, sepia_g, sepia_b], axis=2)

    return np.clip(result, 0, 255).astype(np.uint8)


def apply_negative(image):
    return (255 - image).astype(np.uint8)


def update_display(img):
    pygame_image = pygame.surfarray.make_surface(img.swapaxes(0, 1))
    screen.blit(pygame_image, (150, 50))
    pygame.display.flip()


update_display(original_image)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_UP:
                current_brightness = min(current_brightness + 20, 200)
                result = apply_corrections(original_image, current_brightness, current_contrast)
                update_display(result)

            elif event.key == pygame.K_DOWN:
                current_brightness = max(current_brightness - 20, -200)
                result = apply_corrections(original_image, current_brightness, current_contrast)
                update_display(result)

            elif event.key == pygame.K_RIGHT:
                current_contrast = min(current_contrast + 0.2, 2.5)
                result = apply_corrections(original_image, current_brightness, current_contrast)
                update_display(result)

            elif event.key == pygame.K_LEFT:
                current_contrast = max(current_contrast - 0.2, 0.2)
                result = apply_corrections(original_image, current_brightness, current_contrast)
                update_display(result)

            elif event.key == pygame.K_SPACE:
                current_brightness = 0
                current_contrast = 1.0
                update_display(original_image)

            elif event.key == pygame.K_s:
                corrected = apply_corrections(original_image, current_brightness, current_contrast)
                result = apply_sepia(corrected)
                update_display(result)

            elif event.key == pygame.K_n:
                corrected = apply_corrections(original_image, current_brightness, current_contrast)
                result = apply_negative(corrected)
                update_display(result)

pygame.quit()