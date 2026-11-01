package __PKG__.core.datastore

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject

private val Context.sessionDataStore: DataStore<Preferences> by preferencesDataStore("session")

/** Flags persistidos expuestos como Flow; nunca de forma bloqueante. */
class SessionStore @Inject constructor(private val context: Context) {

    private val loggedKey = booleanPreferencesKey("logged_in")

    val isLoggedIn: Flow<Boolean> = context.sessionDataStore.data.map { it[loggedKey] ?: false }

    suspend fun setLoggedIn(value: Boolean) {
        context.sessionDataStore.edit { it[loggedKey] = value }
    }
}
