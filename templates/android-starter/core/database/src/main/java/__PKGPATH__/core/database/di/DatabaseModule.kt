package __PKG__.core.database.di

import android.content.Context
import androidx.room.Room
import __PKG__.core.database.StarterDatabase
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun database(@ApplicationContext context: Context): StarterDatabase =
        Room.databaseBuilder(context, StarterDatabase::class.java, "starter.db").build()

    @Provides
    fun userDao(db: StarterDatabase) = db.userDao()
}
