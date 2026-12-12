#include <KWindowEffects>
#include <QWindow>

extern "C" void findor_enable_blur(void* window) {
    auto* qwindow = static_cast<QWindow*>(window);

    if (qwindow) {
        KWindowEffects::enableBlurBehind(qwindow, true);
    }
}