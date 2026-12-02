function(download_assets asset_root source_dir)
  if(source_dir STREQUAL "")
    return()
  endif()
  if(SHANDALAR_ASSET_BUCKET)
    if(NOT SHANDALAR_ASSET_ENDPOINT)
      message(FATAL_ERROR "SHANDALAR_ASSET_ENDPOINT is required with SHANDALAR_ASSET_BUCKET")
    endif()
    find_program(SHANDALAR_AWS_EXECUTABLE aws REQUIRED)
  endif()
  string(REGEX REPLACE "^/+|/+$" "" asset_root "${asset_root}")
  foreach(asset_path IN LISTS ARGN)
    set(local_path "${source_dir}/${asset_path}")
    if(NOT EXISTS "${local_path}")
      string(TOLOWER "${asset_path}" url_path)
      string(REPLACE "\\" "/" url_path "${url_path}")
      get_filename_component(asset_dir "${local_path}" DIRECTORY)
      file(MAKE_DIRECTORY "${asset_dir}")
      message(STATUS "Downloading asset: ${asset_path}")
      if(SHANDALAR_ASSET_BUCKET)
        # AWS credentials come from the environment, never CMake cache entries.
        execute_process(
          COMMAND "${SHANDALAR_AWS_EXECUTABLE}" s3 cp
                  "s3://${SHANDALAR_ASSET_BUCKET}/${url_path}" "${local_path}"
                  --endpoint-url "${SHANDALAR_ASSET_ENDPOINT}"
                  --region auto --only-show-errors
          RESULT_VARIABLE status_code
          ERROR_VARIABLE status_message)
      else()
        file(DOWNLOAD "https://shandalar-dot-dev-test.pages.dev/${asset_root}/${url_path}"
             "${local_path}"
             STATUS download_status)
        list(GET download_status 0 status_code)
        list(GET download_status 1 status_message)
      endif()
      if(NOT status_code EQUAL 0)
        file(REMOVE "${local_path}")
        message(FATAL_ERROR "Failed to download ${url_path}: ${status_message}")
      endif()
    endif()
  endforeach()
endfunction()
