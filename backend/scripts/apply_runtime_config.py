import sys
import json
import os

def safe_load(path):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def safe_save(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main():
    # Args: free_prompts, slide_duration_ms
    free_prompts = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    slide_duration_ms = int(sys.argv[2]) if len(sys.argv) > 2 else 4000

    guest_path = os.path.join('backend', 'data', 'guest_config.json')
    carousel_path = os.path.join('backend', 'data', 'carousel_slides.json')

    guest = safe_load(guest_path)
    guest['free_prompts'] = free_prompts
    safe_save(guest_path, guest)

    carousel = safe_load(carousel_path)
    carousel['slide_duration_ms'] = slide_duration_ms
    safe_save(carousel_path, carousel)

    print(f"Updated guest_config.json free_prompts={free_prompts}")
    print(f"Updated carousel_slides.json slide_duration_ms={slide_duration_ms}")


if __name__ == '__main__':
    main()

