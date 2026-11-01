package __PKG__.feature.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import __PKG__.core.domain.usecase.GetUsersUseCase
import __PKG__.core.model.ResultValue
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class HomeViewModel @Inject constructor(
    private val getUsers: GetUsersUseCase,
) : ViewModel() {

    private val _uiState = MutableStateFlow(HomeUiState())
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()

    init {
        viewModelScope.launch {
            getUsers.observe()
                .catch { error -> _uiState.value = HomeUiState(isLoading = false, error = error.message) }
                .collect { users -> _uiState.value = HomeUiState(isLoading = false, users = users) }
        }
        refresh()
    }

    fun refresh() {
        viewModelScope.launch {
            when (val result = getUsers()) {
                is ResultValue.Success ->
                    _uiState.value = HomeUiState(isLoading = false, users = result.data)
                is ResultValue.Error ->
                    _uiState.value = HomeUiState(isLoading = false, error = result.message)
            }
        }
    }
}
