#include "usbdrvce.h"
typedef struct {usb_device_t dev;} srl_device_t;
#define SRL_INTERFACE_ANY 255
#define SRL_SUCCESS 0
int srl_Open(srl_device_t *,usb_device_t, uint8_t *,size_t,int,int);
int srl_Write(srl_device_t *, const void*,size_t);
int srl_Read(srl_device_t *,void*,size_t);
void srl_Close(srl_device_t *);
usb_error_t srl_UsbEventCallback(usb_event_t,void*,usb_callback_data_t*);
const void *srl_GetCDCStandardDescriptors(void);
