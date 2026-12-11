class Solution {
    public int[] runningSum(int[] nums) {
        int running_sum=0;
        int[] arr= new int[nums.length];
        for(int i =0;i<nums.length;i++){
            running_sum+=nums[i];
            arr[i]= running_sum;
        }
        return arr;
    }
}
