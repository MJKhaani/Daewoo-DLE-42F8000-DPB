# Omit bundled handset utilities, mail clients, demo wallpapers and editors.
# Keep CalendarProvider, input methods, Launcher2, media and TV dependencies.
MJK_OMIT_APPS := Calculator Calendar DeskClock Email Exchange2 VideoEditor \
    Galaxy4 HoloSpiralWallpaper LiveWallpapers LiveWallpapersPicker \
    MagicSmokeWallpapers NoiseField PhaseBeam VisualizationWallpapers PhotoTable
product_MODULES := $(filter-out $(MJK_OMIT_APPS),$(product_MODULES))
