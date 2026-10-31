pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositories {
        google()
        mavenCentral()
    }
}

include(":app")
include(":feature:login")
include(":feature:home")
include(":core:domain")
include(":core:data")
include(":core:network")
include(":core:database")
include(":core:ui")
