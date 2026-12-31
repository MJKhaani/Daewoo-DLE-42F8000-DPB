# Android 4.4.4 system-only bring-up. No stock framework or vendor binaries.
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base.mk)

PRODUCT_NAME := mjk_sky6369
PRODUCT_DEVICE := sky6369
PRODUCT_BRAND := Daewoo
PRODUCT_MODEL := DLE-42F8000-DPB
PRODUCT_MANUFACTURER := Skyworth

PRODUCT_PROPERTY_OVERRIDES += \
    ro.config.low_ram=true \
    ro.sf.lcd_density=160
