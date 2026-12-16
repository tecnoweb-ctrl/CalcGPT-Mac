#ifndef USB_STUB_H
#define USB_STUB_H
#include <stddef.h>
#include <stdint.h>
typedef void *usb_device_t;
typedef int usb_error_t;
typedef int usb_event_t;
typedef void usb_callback_data_t;
enum {USB_SUCCESS=0,USB_HOST_CONFIGURE_EVENT,USB_DEVICE_DISCONNECTED_EVENT,USB_SKIP_HUBS,USB_DEFAULT_INIT_FLAGS};
usb_error_t usb_Init(usb_error_t (*)(usb_event_t,void *,usb_callback_data_t *),void*,const void*,int);
usb_device_t usb_FindDevice(void*,void*,int);
void usb_HandleEvents(void);
void usb_Cleanup(void);
#endif
