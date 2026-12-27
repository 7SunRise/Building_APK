package org.example.automation;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.PixelFormat;
import android.hardware.display.DisplayManager;
import android.hardware.display.VirtualDisplay;
import android.media.Image;
import android.media.ImageReader;
import android.media.projection.MediaProjection;
import android.media.projection.MediaProjectionManager;
import android.os.Handler;
import android.os.HandlerThread;
import android.util.DisplayMetrics;
import android.view.WindowManager;

import android.os.Environment;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

import java.nio.ByteBuffer;

public class ScreenCapture {
    private MediaProjection mediaProjection;
    private VirtualDisplay virtualDisplay;
    private ImageReader imageReader;
    private HandlerThread handlerThread;
    private Handler handler;
    private Context appContext;
    private static volatile boolean saveNextFrame = false;

    public static void requestSave() {
        saveNextFrame = true;
    }

    public void init(Activity activity, Intent permissionResultData) {
        this.appContext = activity.getApplicationContext();

        MediaProjectionManager manager = (MediaProjectionManager) activity.getSystemService(Context.MEDIA_PROJECTION_SERVICE);
        mediaProjection = manager.getMediaProjection(Activity.RESULT_OK, permissionResultData);

        if (mediaProjection == null) {
            throw new IllegalStateException("MediaProjection not granted");
        }

        DisplayMetrics metrics = context.getResources().getDisplayMetrics();
        activity.getWindowManager().getDefaultDisplay().getMetrics(metrics);
        int width = metrics.widthPixels;
        int height = metrics.heightPixels;
        int density = metrics.densityDpi;

        handlerThread = new HandlerThread("ScreenCaptureThread");
        handlerThread.start();
        handler = new Handler(handlerThread.getLooper());

        imageReader = ImageReader.newInstance(width, height, PixelFormat.RGBA_8888, 2);
        imageReader.setOnImageAvailableListener(reader -> {
            Image image = reader.acquireLatestImage();
            if (image == null) return;

            try {
                Image.Plane plane = image.getPlanes()[0];
                ByteBuffer buffer = plane.getBuffer();

                // 1. Обязательно сбрасываем позицию буфера в начало
                buffer.rewind();

                // 2. Динамически получаем параметры выравнивания
                int pixelStride = plane.getPixelStride();
                int rowStride = plane.getRowStride();
                int width = image.getWidth();
                int height = image.getHeight();

                // 3. Вычисляем размер padding'а и полную ширину буфера
                int rowPadding = rowStride - pixelStride * width;
                int bitmapFullWidth = width + rowPadding / pixelStride;

                // 4. Создаём Bitmap с учётом padding'а
                Bitmap rawBitmap = Bitmap.createBitmap(
                        bitmapFullWidth, height, Bitmap.Config.ARGB_8888
                );
                rawBitmap.copyPixelsFromBuffer(buffer);

                // 5. Обрезаем лишние пиксели справа, получая реальное изображение
                Bitmap finalBitmap = Bitmap.createBitmap(
                        rawBitmap, 0, 0, width, height
                );

                // Освобождаем промежуточный Bitmap
                rawBitmap.recycle();

                if (saveNextFrame && appContext != null) {
                    saveNextFrame = false;
                    String path = saveBitmapToAppFolder(appContext, finalBitmap);
                    android.util.Log.i("ScreenCapture", "Saved screenshot: " + path);
                }

                // 6. Передаём finalBitmap в вашу логику (OpenCV / Python)
                // processFrame(finalBitmap);

            } finally {
                // 7. Image нужно закрывать в любом случае
                image.close();
            }
        }, handler);

        virtualDisplay = mediaProjection.createVirtualDisplay(
                "ScreenCapture",
                width, height, density,
                DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,
                imageReader.getSurface(),
                null, handler
        );
    }

    public void stop() {
        if (virtualDisplay != null) virtualDisplay.release();
        if (imageReader != null) imageReader.close();
        if (mediaProjection != null) mediaProjection.stop();
        if (handlerThread != null) handlerThread.quitSafely();
    }

    /**
    * Сохраняет Bitmap в приватную папку приложения Pictures.
    * Контекст приложения (можно получить из Activity).
    * Изображение для сохранения.
    * Путь к сохранённому файлу или null в случае ошибки.
    */
    public static String saveBitmapToAppFolder(Context context, Bitmap bitmap) {
        // 1. Получаем директорию Pictures внутри приватной папки приложения
        File picturesDir = context.getExternalFilesDir(Environment.DIRECTORY_PICTURES);
        if (picturesDir == null) {
            // Внешнее хранилище недоступно
            return null;
        }

        // 2. Создаём папку, если её ещё нет
        if (!picturesDir.exists()) {
            picturesDir.mkdirs();
        }

        // 3. Генерируем уникальное имя файла с временной меткой
        String timeStamp = new SimpleDateFormat("yyyyMMdd_HHmmss", Locale.getDefault()).format(new Date());
        String fileName = "SCREEN_" + timeStamp + ".png";
        File imageFile = new File(picturesDir, fileName);

        // 4. Записываем Bitmap в файл
        try (FileOutputStream fos = new FileOutputStream(imageFile)) {
            // Формат PNG (без потерь) или JPEG (меньше размер). Для тестов PNG нагляднее.
            bitmap.compress(Bitmap.CompressFormat.PNG, 100, fos);
            return imageFile.getAbsolutePath(); // Возвращаем путь для отладки
        } catch (IOException e) {
            e.printStackTrace();
            return null;
        }
    }

    private Context appContext;
    private static volatile boolean saveNextFrame = false;

    public static void requestSave() {
        saveNextFrame = true;
    }
}