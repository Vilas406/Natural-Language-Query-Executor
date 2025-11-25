from django.urls import path
from . import views  # Import views so you can use the functions defined in it
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('api/chat/', views.chat_view, name='chat'),  # Endpoint for chat functionality
    path('api/upload-pdf/', views.upload_pdf, name='upload-pdf'),  # Endpoint for PDF upload
    path('api/query-pdf/', views.query_pdf, name='query-pdf'),  # Endpoint for querying PDFs
    path('api/podcast/', views.generate_podcast_from_pdf, name='podcast'),  # New endpoint for podcast
    path('api/csv_agent/',views.csv_agent,name='csv_agent'),
    path('api/csv_upload/',views.upload_csv, name='upload_csv')
]

if settings.DEBUG:  # Serve media files only in development
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)