import pygame
import cv2
import numpy as np

pygame.init()
screen = pygame.display.set_mode((800, 600))
image_cv2 = cv2.imread('lenin.png')
image_cv2 = cv2.cvtColor(image_cv2, cv2.COLOR_BGR2RGB)
original_image = image_cv2.copy()

R_factor = 1.0
G_factor = 1.0
B_factor = 1.0
hue_shift = 0.0
saturation = 1.0


def apply_corrections(image):
    img_float = image.astype(np.float32)

    img_float[:, :, 0] *= R_factor
    img_float[:, :, 1] *= G_factor
    img_float[:, :, 2] *= B_factor

    img_float = np.clip(img_float, 0, 255)

    img_hsv = cv2.cvtColor(img_float.astype(np.uint8), cv2.COLOR_RGB2HSV)
    img_hsv = img_hsv.astype(np.float32)

    img_hsv[:, :, 0] = (img_hsv[:, :, 0] + hue_shift) % 180

    img_hsv[:, :, 1] = np.clip(img_hsv[:, :, 1] * saturation, 0, 255)

    img_rgb = cv2.cvtColor(img_hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)

    return img_rgb


def update_display(img):
    pygame_image = pygame.surfarray.make_surface(img.swapaxes(0, 1))
    screen.fill((0, 0, 0))
    screen.blit(pygame_image, (150, 50))
    pygame.display.flip()


update_display(original_image)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            keys = pygame.key.get_pressed()

            if keys[pygame.K_r] and keys[pygame.K_UP]:
                R_factor = min(R_factor + 0.1, 2.0)
            elif keys[pygame.K_r] and keys[pygame.K_DOWN]:
                R_factor = max(R_factor - 0.1, 0.0)

            elif keys[pygame.K_g] and keys[pygame.K_UP]:
                G_factor = min(G_factor + 0.1, 2.0)
            elif keys[pygame.K_g] and keys[pygame.K_DOWN]:
                G_factor = max(G_factor - 0.1, 0.0)

            elif keys[pygame.K_b] and keys[pygame.K_UP]:
                B_factor = min(B_factor + 0.1, 2.0)
            elif keys[pygame.K_b] and keys[pygame.K_DOWN]:
                B_factor = max(B_factor - 0.1, 0.0)

            elif keys[pygame.K_t] and keys[pygame.K_UP]:
                hue_shift = (hue_shift + 10) % 180
            elif keys[pygame.K_t] and keys[pygame.K_DOWN]:
                hue_shift = (hue_shift - 10) % 180

            elif keys[pygame.K_s] and keys[pygame.K_UP]:
                saturation = min(saturation + 0.1, 2.0)
            elif keys[pygame.K_s] and keys[pygame.K_DOWN]:
                saturation = max(saturation - 0.1, 0.0)

            elif keys[pygame.K_SPACE]:
                R_factor = 1.0
                G_factor = 1.0
                B_factor = 1.0
                hue_shift = 0.0
                saturation = 1.0
                update_display(original_image)

            elif keys[pygame.K_ESCAPE]:
                running = False

            result = apply_corrections(original_image)
            update_display(result)


pygame.quit()