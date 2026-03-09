import json
import threading

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from backend.content_queue import task_content_queue

stop_lock = threading.Lock()

@require_POST
@csrf_exempt
def get_text(request):
    data = json.loads(request.body)
    content = data.get('content', 'null').strip()
    task_content_queue.put(content)
    return JsonResponse({'message': 'success'})