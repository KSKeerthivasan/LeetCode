class Solution {
    public String triangleType(int[] nums) {
        String tri="";
        int side1=nums[0]+nums[1];
        int side2=nums[1]+nums[2];
        int side3=nums[2]+nums[0];
        if(side1<=nums[2]){
            return "none";
        }else if(side2<=nums[0]){
            return "none";
        }else if(side3<=nums[1]){
            return "none";
        }

        if(nums[0]==nums[1]&&nums[0]==nums[2]){
            return "equilateral";
        }else if(nums[0]==nums[1] || nums[0]==nums[2] || nums[1]==nums[2]){
            return "isosceles";
        }else{
            return "scalene";
        }
    }
}
