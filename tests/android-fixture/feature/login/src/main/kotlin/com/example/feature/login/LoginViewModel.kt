package com.example.feature.login

import androidx.lifecycle.ViewModel
import com.example.core.domain.GetUserUseCase
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

sealed interface LoginUiState {
    data object Loading : LoginUiState
    data class Ready(val name: String) : LoginUiState
}

class LoginViewModel(private val getUser: GetUserUseCase) : ViewModel() {
    private val _state = MutableStateFlow<LoginUiState>(LoginUiState.Loading)
    val state: StateFlow<LoginUiState> = _state
}
